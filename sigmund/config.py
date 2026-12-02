import os
import logging
logger = logging.getLogger('sigmund')
page_title = 'Sigmund AI'
ai_name = 'Sigmund'

# THEME
#
# The stylesheet defines the main application stylesheet. Pygments is the
# stylesheet used for syntax highlighting in messages. CodeMirror is the 
# style of the workspace.
themes = {
    'original' : {
        'stylesheet': 'original',
        'pygments': 'monokai',
        'codemirror': 'monokai'
    },
    'monokai' : {
        'stylesheet': 'monokai',
        'pygments': 'monokai',
        'codemirror': 'monokai'
    },
    'solarized-light' : {
        'stylesheet': 'solarized-light',
        'pygments': 'solarized-light',
        'codemirror': 'solarized light'
    },
    'solarized-dark' : {
        'stylesheet': 'solarized-dark',
        'pygments': 'solarized-dark',
        'codemirror': 'solarized dark'
    }
}

# SERVER
#
# The external server address, that is, the URL that users visit
server_url = os.environ.get('FLASK_SERVER_URL', 'http://127.0.0.1:5000')
# The port at which the flask server is running internally. This can be
# different from the server URL if the app is running behind a proxy that
# redirects
flask_port = int(os.environ.get('FLASK_PORT', 5000))
# The flask host arhument where all 0s means listen to all incoming addresses
flask_host = os.environ.get('FLASK_HOST', '0.0.0.0')
# The secret key is used for logging in. This should be a long and arbitrary
# string that is hard to guess. This should not be shared
flask_secret_key = os.environ.get('FLASK_SECRET_KEY', '0123456789ABCDEF')
# A secret salt that is used to encrypt the messages on disk in combination
# with the user password
encryption_salt = os.environ.get('SIGMUND_ENCRYPTION_SALT', '0123456789ABCDEF').encode()

# PROMPT HISTORY
#
# The maximum length of a prompt in characters. If the prompt exceeds this 
# length, the start will be summarized.
max_prompt_length = 100_000
# The length of the prompt to be summarized.
condense_chunk_length = 10000

# MESSAGES
# The default title of a new conversation
default_conversation_title = 'New conversation'

# LIMITS
#
# Maximum number of characters in a single message
max_message_length = os.environ.get('SIGMUND_MAX_MESSAGE_LENGTH', 500_000)
anthropic_max_thinking_tokens = 2048
# How often the model can retry if an error occurs. This is limited to avoid
# infinite loops
retry_budget = 3
# The maximum size of a message during search. This is limited to avoid 
# decrypting very large messages during search. These likely contain image or 
# other data anyway.
max_message_search_size = 500_000

# LOGGING
#
# When set to True, replies will be logged. This should disabled during 
# production for privacy.
log_replies = os.environ.get('SIGMUND_LOG_REPLIES', False)

# MODELS
#
# The API keys should not be shared
openai_api_key = os.environ.get('OPENAI_API_KEY', None)
anthropic_api_key = os.environ.get('ANTHROPIC_API_KEY', None)
mistral_api_key = os.environ.get('MISTRAL_API_KEY', None)
bfl_api_key = os.environ.get('BFL_API_KEY', None)
z_api_key = os.environ.get('Z_API_KEY', None)
# Force dummy model for development purposes
dummy_model = int(os.environ.get("SIGMUND_DUMMY_MODEL", False))
# Supported models are continuously updated. See sigmund.model for more
# information.
# Model configuations are combinations of models that can be used together
# - The search model is used to formulate search queries and evaluate whether
#   documents are relevant. This can be a cheap model.
# - The condense model is used to summarize message history when the 
#   conversation becomes too long. This can also be a cheap model.
# - The answermodel generates the actual answer. This should be a very capable
#   model
model_config = {
    'openai': {
        'condense_model': 'gpt-5.6-luna',
        'public_model': 'gpt-5.4-nano',
        'answer_model': 'gpt-5.6-terra'
    },
    'openai_thinking': {
        'condense_model': 'gpt-5.6-luna',
        'public_model': 'gpt-5.4-nano',
        'answer_model': 'gpt-5.6-sol'
    },
    'anthropic': {
        'condense_model': 'claude-5-5-haiku',
        'public_model': 'claude-5-5-haiku',
        'answer_model': 'claude-5-5-sonnet-thinking'
    },
    'anthropic_thinking': {
        'condense_model': 'claude-5-5-haiku',
        'public_model': 'claude-5-5-haiku',
        'answer_model': 'claude-5-1-fable-thinking'
    },
    'mistral': {
        'condense_model': 'mistral-small-latest',
        'public_model': 'mistral-small-latest',
        'answer_model': 'mistral-zai-glm-latest',
        'attachment_model': 'mistral-medium-3-5',
    },
    'mistral_small': {
        'condense_model': 'mistral-small-latest',
        'public_model': 'mistral-small-latest',
        'answer_model': 'mistral-small-latest',
        'attachment_model': 'mistral-small-latest',
    },
    'z': {
        'condense_model': 'GLM-5.3-flash-thinking',
        'public_model': 'GLM-5.3-flash-thinking',
        'answer_model': 'GLM-5.3-thinking',
        'vision_model': 'GLM-5.3-flash'
    },
    'dummy': {
        'condense_model': 'dummy',
        'public_model': 'dummy',
        'answer_model': 'dummy'
    }
}
# Model-specific keyword arguments that are passed to the message generation
# functions
anthropic_kwargs = {
    'max_tokens': 64_000
}
openai_kwargs = {'reasoning_effort': 'none'}
mistral_kwargs = {}

# The model token rate is used to convert model-specific consumption to a 
# standardized usage measure. The model names below are those defined in the 
# model module (not the aliases used above). The weekly token limit is set such
# that it corresponds to 10 dollars over a 7 day range.
# The maximum number of tokens that can be consumed per hour by the answer
# model.
suspended_message = 'Sorry, I can\'t reply right now, because we detected unusual activity on your account. Please visit [this page](/suspended) to learn more.'
hourly_token_limit = 5e6
hourly_limit_exceeded_message = '''Sorry, I can't reply right now, because you have reached the hourly usage limit. This limit exists to avoid run-away conversations from incurring high costs. Don't worry, within at most an hour we'll be able to talk to again.

In the meanwhile, why not review our [fair-use policy](/fair-use)? This includes suggestions to keep usage under control in the future. \U0001f6a6\u23f3\U0001f917
'''
weekly_token_limit = 1e7
weekly_limit_exceeded_message = '''Sorry, I can't reply right now, because you have exhausted your weekly (fair-use) credit allowance. You will automatically be able to use Sigmund again in a while (at most seven days). Alternatively, if you need to continue using Sigmund now, you can [buy extra credits](/store/buy-extra-credits).

In the meanwhile, why not review our [fair-use policy](/fair-use)? This includes suggestions to keep usage under control in the future. \U0001f6a6\u23f3\U0001f917
'''
weekly_token_range = 7
model_token_rate = {
    'claude-haiku-5-5': {
        'output': .5,
        'input': .1,
        'cache_read_input': .01,
        'cache_write_input': .0125
    },
    'claude-sonnet-5-5': {
        'output': 10,
        'input': 2,
        'cache_read_input': 3 * .1,
        'cache_write_input': 3 * 1.25
    },
    'claude-fable-5-1': {
        'output': 50,
        'input': 10,
        'cache_read_input': 10 * .1,
        'cache_write_input': 10 * 1.25
    },
    'gpt-5.6-sol': {
        'output': 30,
        'input': 5,
        'cache_read_input': 5 * .1
    },
    'gpt-5.6-terra': {
        'output': 15,
        'input': 2.5,
        'cache_read_input': 2.5 * .1
    },
    'gpt-5.6-luna': {
        'output': 6,
        'input': 1,
        'cache_read_input': 1 * .1
    },    
    'gpt-5.4-mini': {
        'output': 4.5,
        'input': .75,
        'cache_read_input': .75 * .1
    },
    'gpt-5.4-nano': {
        'output': 1.25,
        'input': .20,
        'cache_read_input': .25 * .1
    },
    'mistral-medium-3-5': {
        'output': 7.5,
        'input': 1.5,
    },
    'mistral-small-latest': {
        'output': .6,
        'input': .15,
    },
    'mistral-large-4': {
        'output': 4.18,
        'input': 1.36
    },
    'zai-glm-latest': {
        'output': 4.4,
        'input': 1.4,
        'cache_read_input': .25 * 1.4
    },
    'GLM-5.3': {
        'output': 4.4,
        'input': 1.4,
        'cache_read_input': .25 * 1.4
    },
    'GLM-5.3-flash': {
        'output': 0.5,
        'input': 0.15,
        'cache_read_input': .25 * .15
    }
}


# NOTES
#
# Maximum number of notes per conversation
max_notes = 20
# Maximum length of a single note in characters
max_note_length = 100_000

# SETTINGS
#
# These are default values for settings, which are stored in the database.
settings_default = {
    # Theme
    'theme' : 'monokai',
    # Indicates the model configuration as specified above
    'model_config': 'mistral',
    # Indicates which tools are enabled. Other tools are disabled by default.
    # Similarly, knowledge is disabled by default.
    'tool_add_note': 'true',
    'tool_update_note': 'true',
    'tool_remove_note': 'true',
    'tool_save_workspace_as_note': 'true',
    'tool_update_workspace_content': 'true',
    'tool_multiple_tools': 'true'
}


# OPENALEX
openalex_api_key = os.environ.get('OPENALEX_API_KEY', None)

# DOCUMENTATION
#

# Enables library search
search_enabled = True
# The library is organized into collections
search_collections = {'opensesame', 'datamatrix', 'forum'}
# The maximum distance should be determined empirically by comparing distances
# between realistic queries and relevant document, and unrelated queries and the
# documentation.
search_max_distance = 1.15
# If no results are found, we try again with a higher threshold. This may be
# necessary especially for short questions.
search_max_distance_fallback = 1.35
# The minimum length of the search query. If the query is shorter, we previous
# messages are prepended until the query reaches the minimum length or there are
# no more messages.
search_min_query_length = 1000
# We also have a maximum query length, because the embedding model has a maximum
# number of tokens. We truncate longer queries.
search_max_query_length = 10000
# The number of documents. This applies separately to regular documentation and
# howtos, and does not include foundation documents.
search_docs_max = 2
# The embedding model used for search. This has the name of an OpenAI embedding
# model
search_embedding_model = 'text-embedding-3-large'
# The number of documents and maximum number of words that is kept for public 
# search
public_search_docs_max = 4
public_search_max_doc_length = 1000
search_persist_directory = "library"
search_embedding_provider = "openai"
search_embedding_model = "text-embedding-3-large"


# MCP SERVER
#
# The Sigmund MCP server is a separate process (see sigmund/mcp_server.py)
# that exposes the documentation search as a `search_documentation` tool
# for external MCP clients. It reads its configuration from this same
# config file, and requires the `mcp` package to be installed.
mcp_enabled = bool(int(os.environ.get('SIGMUND_MCP_ENABLED', 0)))
# The bearer token that MCP clients must provide in an Authorization header.
mcp_bearer_token = os.environ.get('SIGMUND_MCP_BEARER_TOKEN', None)
# The address to bind the MCP server to. The default is localhost only, so
# that in production the server sits behind a reverse proxy that provides
# public exposure and TLS. Do not bind to 0.0.0.0 unless you install
# additional firewall rules.
mcp_host = os.environ.get('SIGMUND_MCP_HOST', '127.0.0.1')
# The port to listen on. 8010 is used instead of the common default of 8000,
# because on the dev machine 8000 was already in use.
mcp_port = int(os.environ.get('SIGMUND_MCP_PORT', 8010))
# The external (public) URL at which the MCP server is reachable, without
# trailing slash, for example https://sigmundai.eu:8010/mcp. This is used
# as the OAuth issuer and resource URL, and the hostname of this URL is
# added to the transport's Host-header allowlist (DNS-rebinding
# protection). Therefore, the hostname must match the public domain name
# through which MCP clients reach the server.
mcp_issuer = os.environ.get(
    'SIGMUND_MCP_SERVER_URL', server_url.rstrip('/')) + '/mcp'



def validate_user(username, password):
    """user_validation.validate() should connect to an authentication system
    that verifies the account. 

    Parameters
    ----------
    username : str
        Lowercase. Whitespace has been stripped.
    password : str
        Whitespace has been stripped.

    Returns
    -------
    (str, str) or None:
        If the user is validated, a (username, email) is returned. The username
        is typically equal to the `username` parameter, but in some cases it may
        differ, for example if the user logs in with an email address instead of
        the actual username. If the user is not validated, None is returned.
    """
    try:
        import user_validation
    except ImportError:
        logger.info('no user validation script found')
        return username, f'{username}@domain.eu'
    logger.info('using validation script')
    return user_validation.validate(username, password)


# SUBSCRIPTIONS
#
# Enable this to activate the Stripe-based subscription functionality.
subscription_required = bool(
    int(os.environ.get('SIGMUND_SUBSCRIPTION_REQUIRED', 0)))
# This is the duration of the subscription in days. This should be set to a bit
# longer than a month to provide a grace period in case of payment issues.
subscription_length = 50
#
# Stripe is a payment portal. The information below should not be shared
#
# The Price ID identifies the product. You can find it in the product catalog
# of the Stripe dashboard.
stripe_subscription_price_id = os.environ.get('STRIPE_SUBSCRIPTION_PRICE_ID', None)
stripe_extra_credits_price_id = os.environ.get('STRIPE_EXTRA_CREDITS_PRICE_ID', None)
# The publishable key is the API keys section of the Developers dashboard
stripe_publishable_key = os.environ.get('STRIPE_PUBLISHABLE_KEY', None)
# The secret (API) key is the API keys section of the Developers dashboard
stripe_secret_key = os.environ.get('STRIPE_SECRET_KEY', None)
# The webhook secret is used to ensure that webhook calls actually come from
# stripe
stripe_webhook_secret = os.environ.get('STRIPE_WEBHOOK_SECRET', None)
# Additional keywords passed to stripe.checkout.Session.create to customize
# the checkout process
stripe_checkout_keywords = dict(
    allow_promotion_codes=True,
    allowed_payment_method_types=['card', 'ideal', 'bancontact', 'paypal'])

# GOOGLE LOGIN
#
google_login_enabled = True
google_client_id = os.environ.get("GOOGLE_CLIENT_ID", None)
google_client_secret = os.environ.get("GOOGLE_CLIENT_SECRET", None)
google_discovery_url = (
    "https://accounts.google.com/.well-known/openid-configuration"
)

# ADMIN
#
# A list of user IDs that have access to the admin dashboard at /admin.
# Set via SIGMUND_ADMIN_USER_IDS as a comma-separated list of integer IDs,
# e.g. SIGMUND_ADMIN_USER_IDS=1,42
admin_user_ids = [
    int(uid.strip())
    for uid in os.environ.get('SIGMUND_ADMIN_USER_IDS', '').split(',')
    if uid.strip().isdigit()
]

# LIBRECHAT
#
# Sigmund can push subscription state and purchased credits to a LibreChat
# server, which gates chat access on them. The client is in
# sigmund/librechat.py; see dev-docs/librechat-sync.md for the full setup.
# Disabled by default.
librechat_enabled = bool(int(os.environ.get('SIGMUND_LIBRECHAT_ENABLED', 0)))
# The base URL of the LibreChat server, without a trailing slash. Both
# servers usually run on the same machine, so the default is the local
# LibreChat port.
librechat_url = os.environ.get(
    'SIGMUND_LIBRECHAT_URL', 'http://127.0.0.1:3080').rstrip('/')
# The shared secret, which must be equal to LibreChat's
# SUBSCRIPTION_SYNC_SECRET.
librechat_secret = os.environ.get('SIGMUND_LIBRECHAT_SECRET', None)

# OIDC PROVIDER
#
# Allows other applications (e.g. LibreChat) to use Sigmund's login as single
# sign-on. Disabled by default. See dev-docs/librechat-oidc.md.
#
# Set SIGMUND_OIDC_ENABLED=1 to enable the provider. If the settings below are
# incomplete or unsafe, the provider is skipped and an error is logged, but
# Sigmund itself keeps running.
oidc_enabled = bool(int(os.environ.get('SIGMUND_OIDC_ENABLED', 0)))
# The issuer must exactly match the URL that the client uses to reach Sigmund,
# without a trailing slash, e.g. https://sigmundai.eu
oidc_issuer = os.environ.get('SIGMUND_OIDC_ISSUER', server_url).rstrip('/')
# The single client that is allowed to use the provider
oidc_client_id = os.environ.get('SIGMUND_OIDC_CLIENT_ID', 'librechat')
# A long random string (at least 32 characters). Do not share.
oidc_client_secret = os.environ.get('SIGMUND_OIDC_CLIENT_SECRET', None)
# Comma-separated list of exact redirect URIs, e.g.
# https://lc.sigmundai.eu/oauth/openid/callback
oidc_redirect_uris = [
    uri.strip()
    for uri in os.environ.get('SIGMUND_OIDC_REDIRECT_URIS', '').split(',')
    if uri.strip()
]
# Comma-separated list of exact post-logout redirect URIs that /oidc/logout
# may send the user to, e.g. https://lc.sigmundai.eu/login. This must match
# the client's post-logout URI (LibreChat defaults to ${DOMAIN_CLIENT}/login).
# URIs must use https, and are validated like the redirect URIs above. If a
# client asks for a URI that is not listed, the user is sent to Sigmund's own
# login page instead.
oidc_post_logout_redirect_uris = [
    uri.strip()
    for uri in os.environ.get(
        'SIGMUND_OIDC_POST_LOGOUT_REDIRECT_URIS', '').split(',')
    if uri.strip()
]
# An RSA private key (2048 bits or more, PEM) used to sign ID tokens. Either
# the path to a file, or the PEM itself. The key must be the same for all
# server processes and should be stored outside the repository.
oidc_private_key_file = os.environ.get('SIGMUND_OIDC_PRIVATE_KEY_FILE', None)
oidc_private_key = os.environ.get('SIGMUND_OIDC_PRIVATE_KEY', None)
# Sigmund doesn't store email addresses. Clients receive a derived,
# non-deliverable address in this domain.
oidc_email_domain = os.environ.get('SIGMUND_OIDC_EMAIL_DOMAIN',
                                   'sigmund.invalid')
oidc_client_logout_url = os.environ.get('SIGMUND_OIDC_CLIENT_LOGOUT_URL', None)
oidc_client_logout_redirect_uri = os.environ.get(
    'SIGMUND_OIDC_CLIENT_LOGOUT_REDIRECT_URI', None)