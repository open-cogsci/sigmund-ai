import json
import base64
from pathlib import Path
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import hashes
from flask import redirect, url_for, session, Blueprint, request, \
    make_response
from flask_login import login_user, current_user, logout_user, UserMixin
from .. import config
from .. import utils
from .. import process_sigmund_message
from ..database.manager import DatabaseManager
from ..forms import LoginForm
from ..sigmund import Sigmund
import logging
logger = logging.getLogger('sigmund')
app_blueprint = Blueprint('app', __name__)


class User(UserMixin):
    def __init__(self, username):
        self.id = username
        logger.info(f'initializing user id: {self.id}')


def get_theme():
    return request.cookies.get('theme', config.settings_default['theme'])


def get_sigmund(db_cache='default', transient_settings=None,
                transient_system_prompt=None,
                foundation_document_topics=None):
    config.db_cache = db_cache
    return Sigmund(user_id=current_user.get_id(), persistent=True,
                   encryption_key=session['encryption_key'],
                   transient_settings=transient_settings,
                   transient_system_prompt=transient_system_prompt,
                   foundation_document_topics=foundation_document_topics)


def chat_page():
    # When the user is partly logged out, the missing encryption key can cause a
    # confusing error. We capture this and redirect to the logout page.
    if 'encryption_key' not in session:
        return redirect(url_for('app.logout'))
    sigmund = get_sigmund()
    if config.subscription_required and \
            not sigmund.database.check_subscription():
        return redirect(url_for('store.subscription_page'), code=303)
    if sigmund.limits.suspended():
        return redirect(url_for('app.suspended'), code=303)        
    html_content = ''
    previous_timestamp = None
    previous_answer_model = None
    workspace_content = ''
    workspace_language = 'markdown'
    for i, (role, message, metadata) in enumerate(sigmund.messages.visible_messages()):
        message_id = metadata.get('message_id', 0)
        delete_button = f'<button class="message-delete" onclick="deleteMessage(\'{message_id}\')"><i class="fas fa-trash"></i></button>'
        if role == 'assistant':
            # We escape the HTML tags for all messages, except the first. This is
            # because the first message contains literal HTML content
            html_body = utils.md(
                process_sigmund_message.process_ai_message(
                    message,
                    escape_html=i > 0))
            html_class = 'message-ai'
        else:
            html_body = '<p>' + utils.clean(message, 
                                            escape_html=True,
                                            render=False) + '</p>'
            html_class = 'message-user'
        workspace_content = metadata.get('workspace_content', None)
        workspace_language = metadata.get('workspace_language', None)
        if workspace_content:
            workspace_div = f'''<div class="message-workspace" id="message-workspace-{message_id}">
                <a href="#" onclick="loadMessageWorkspace('{message_id}')">Load workspace</a>
                <pre class="workspace-content">{process_sigmund_message.process_workspace_content(workspace_content)}</pre>
                <div class="workspace-language">{workspace_language}</div>
                </div>'''
        else:
            workspace_div = ''
        if 'sources' in metadata:
            sources_div = '<div class="message-sources">'
            sources = json.loads(metadata['sources'])
            urls = {source['url'] for source in sources if source['url']}
            for url in urls:
                sources_div += f'<a href="{url}">{url}</a><br />'
            sources_div += '</div>'
        else:
            sources_div = ''
        if previous_timestamp != metadata['timestamp']:
            previous_timestamp = metadata['timestamp']
            timestamp_div = f'<div class="message-timestamp">{metadata["timestamp"]}</div>'
        else:
            timestamp_div = ''
        if role == 'assistant' and previous_answer_model != metadata['answer_model']:
            previous_answer_model = metadata['answer_model']
            answer_model_div = f'<div class="message-answer-model">{metadata["answer_model"]}</div>'
        else:
            answer_model_div = ''

        html_content += f'<div class="message {html_class}" data-message-id="{message_id}">{delete_button}{html_body}{workspace_div}{timestamp_div}{answer_model_div}{sources_div}</div>'
    # The user's settings are the defaults updated with the user-specific 
    # settings from the database
    settings = config.settings_default.copy()
    settings.update(sigmund.database.list_settings())
    if workspace_content is None:
        workspace_content = ''
        workspace_language = 'markdown'
    username = sigmund.username()
    return utils.render('chat.html', message_history=html_content,
                        subscription_required=config.subscription_required,
                        username=username,
                        need_login=False,
                        settings=json.dumps(settings),
                        workspace_content=workspace_content,
                        workspace_language=workspace_language,
                        usage=sigmund.limits.usage(),
                        weekly_credits_left=sigmund.limits.weekly_credits_left(),
                        extra_credits_left=sigmund.limits.extra_credits_left(),
                        theme=get_theme())


def _no_store(response):
    """Prevents browsers and proxies from reusing authentication pages."""
    response = make_response(response)
    response.headers['Cache-Control'] = 'no-store'
    response.headers['Pragma'] = 'no-cache'
    return response


def end_user_session():
    """Ends the complete Sigmund session, including persistent login state.

    logout_user() alone leaves our server-side values, such as encryption_key
    and oidc_next, behind. It also only clears a remember cookie when one was
    sent with the request. Clear the session explicitly and unconditionally
    mark the remember cookie for deletion; Flask-Login's after-request handler
    expires the cookie and Flask-Session deletes the empty server-side record.
    """
    session.clear()
    # Flask-Session preserves _permanent in clear(); remove it as well so that
    # an empty session is deleted rather than saved under the old session id.
    session.pop('_permanent', None)
    logout_user()
    session['_remember'] = 'clear'


def _pending_oidc_target():
    """Returns the pending authorization path, or None if it is not local."""
    target = session.get('oidc_next')
    if isinstance(target, str) and target.startswith('/oidc/authorize?'):
        return target
    return None


def post_login_redirect():
    """Completes the current login without retaining stale redirect state.

    A valid OIDC authorization request is continued exactly once after a
    successful login. All other logins go to the regular main page.
    """
    target = session.pop('oidc_next', None)
    if isinstance(target, str) and target.startswith('/oidc/authorize?'):
        return redirect(target)
    return redirect('/')


def _login_failure_endpoint():
    """Keeps a failed login on the same kind of page that started it."""
    if request.endpoint == 'app.oidc_login' or (
            request.endpoint == 'google_login.callback'
            and _pending_oidc_target()):
        return url_for('app.oidc_login', failed=1)
    return url_for('app.login_failed')


def login_failure_redirect():
    return redirect(_login_failure_endpoint())


@app_blueprint.after_app_request
def no_store_authentication_responses(response):
    """Authentication responses must never be reused from a browser cache."""
    if request.endpoint in {
            'app.login', 'app.oidc_login', 'app.login_failed', 'app.logout',
            'google_login.login', 'google_login.callback',
            'oidc.authorize', 'oidc.end_session'}:
        return _no_store(response)
    return response


def login_handler(form, template='chat.html', failed=False):
    if form.validate_on_submit():
        username = form.username.data.strip().lower()
        password = form.password.data.strip()
        username = config.validate_user(username, password)
        if username is None:
            logger.info('log-in failed')
            return login_failure_redirect()
        if isinstance(username, str):
            email = 'unknown@domain.eu'
            logger.warning('user validation didn\'t return email address')
        else:
            username, email = username
        logger.info(f'log-in successful ({username})')
        kdf = PBKDF2HMAC(algorithm=hashes.SHA256(),
                         length=32,
                         salt=config.encryption_salt,
                         iterations=100000,
                         backend=default_backend())
        session.permanent = True
        session['encryption_key'] = base64.urlsafe_b64encode(
            kdf.derive(password.encode()))
        user = User(username)
        login_user(user)
        # Instantiating the DatabaseManager also materializes the user account,
        # so that user details are registered even if the user never visits the chat
        # page (e.g. when logging in through the OIDC provider only).
        DatabaseManager(None, username,
                        encryption_key=session['encryption_key'],
                        email=email)        
        logger.info('initializing encryption key')
        return post_login_redirect()
    html_content = '<div class="message message-ai">' + utils.render('welcome.html') + '</div>'
    return utils.render(
        template, message_history=html_content,
        subscription_required=config.subscription_required,
        form=form,
        need_login=True,
        login_failed=failed,
        username='unknown friend',
        settings='{}',
        workspace_content='',
        workspace_language='',
        usage='0',
        theme=get_theme())


@app_blueprint.route('/terms')
def terms():
    return utils.render(
        'info-page.html',
        content=utils.md(Path('sigmund/static/terms.md').read_text()),
        theme=get_theme())
    
    
@app_blueprint.route('/sigmund-3')
def sigmund_3():
    return utils.render(
        'info-page.html',
        content=utils.md(Path('sigmund/static/sigmund-3.md').read_text()),
        theme=get_theme())


@app_blueprint.route('/suspended')
def suspended():
    return utils.render(
        'info-page.html',
        content=utils.md(Path('sigmund/static/suspended.md').read_text()),
        theme=get_theme())


@app_blueprint.route('/fair-use')
def fair_use():
    return utils.render(
        'info-page.html',
        content=utils.md(Path('sigmund/static/fair-use.md').read_text()),
        theme=get_theme())


@app_blueprint.route('/connectors')
def connectors():
    return utils.render(
        'info-page.html',
        content=utils.md(Path('sigmund/static/connectors.md').read_text()),
        theme=get_theme())


@app_blueprint.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        if 'encryption_key' in session:
            return redirect(url_for('app.chat'))
        # A remember cookie can restore the user without our encryption key.
        # Do not send that partial session through /chat and /logout again.
        end_user_session()
    return login_handler(LoginForm())


@app_blueprint.route('/oidc/login', methods=['GET', 'POST'])
def oidc_login():
    """A simplified login screen that doesn't show the legacy chat window.

    Visiting or reloading this page always starts a fresh authentication:
    stale and partially authenticated sessions are ended instead of being
    bounced through the legacy /chat and /logout routes. The current OIDC
    authorization target is retained, but the previous user is not resumed.
    This also prevents an old remember cookie from silently logging in a
    previous account.
    """
    oidc_next = _pending_oidc_target()
    end_user_session()
    if oidc_next is not None:
        session['oidc_next'] = oidc_next
    return login_handler(
        LoginForm(), template='oidc-login.html',
        failed=request.args.get('failed') == '1')


@app_blueprint.route('/login_failed', methods=['GET', 'POST'])
def login_failed():
    return login_handler(LoginForm(), failed=True)


@app_blueprint.route('/logout')
def logout():
    end_user_session()
    if config.oidc_client_logout_url:
        response = redirect(
            f'{config.oidc_client_logout_url}?redirect_uri='
            f'{config.oidc_client_logout_redirect_uri}')
    else:
        response = redirect(url_for('app.login'))
    return response


@app_blueprint.route('/')
def main():
    if current_user.is_authenticated:
        return chat_page()
    return redirect(url_for('app.login'))


@app_blueprint.route('/chat')
def chat():
    if current_user.is_authenticated:
        return chat_page()
    return redirect(url_for('app.login'))