[TOC]


# Privacy and security


## Does Sigmund send my data to third-party AI model providers?

Yes, Sigmund relies on AI models provided by third parties. Depending on which model you select, Sigmund uses Mistral (EU), Anthropic (US), or OpenAI (US). This means that your data is sent to their servers. Importantly, the terms and conditions under which this happens clearly state that your data will not be used for any purpose other than replying. Your data will *not* be used to train AI models.

An important exception is the Flux.2 model series used for generating images. This is provided BlackForestLabs (BFL), which unfortunately reserves the right to train their models on your data. BFL does not have access to the full conversation, but only to the image prompt, and only when an image is actually generated. Nevertheless, this is an important caveat to be aware of.

The terms of service of the various AI providers can be difficult to find and interpret. A simplified overview can be found on [openrouter.ai](https://openrouter.ai/docs/guides/privacy/provider-logging).

__Sigmund 2__: When you enable expert knowledge, part of the conversation is always sent to OpenAI (also when you have another model provider selected in the menu) to generate so-called text embeddings to search the documentation.


## Does Sigmund send my data to other service providers?

__Sigmund 3__: The Web Search tool uses Tavily.


## Does Sigmund use cookies and trackers?

Sigmund uses cookies to manage your log in. jsdelivr.net and cloudfare.com are used as content-delivery-network (CDN) services. No third-party trackers are used.


## Where is the Sigmund server located?

The Sigmund server is physically located within the European Union, and is hosted by TransIP.


## How secure is Sigmund?

Sigmund uses encryption for all network traffic.

__Sigmund 2__: Messages are encrypted in a way that allows no-one, not even Sigmund's administrators, to read along.

__Sigmund 3__: Messages are not (yet) fully encrypted. We are working on implementing this feature. In the meantime, use Sigmund 2 if full encryption is crucial.


## How is data on Sigmund backed up?

Sigmund does *not* guarantee that data will be preserved. We do not have the capacity to help troubleshoot or recover lost data.


## What user data is stored on Sigmund?

A user account on Sigmund only contains a username, email, messages, and limited information necessary for subscriptions.


## Who owns user data on Sigmund?

The user owns his or her own data.


## How do I delete my user data on Sigmund?

__Sigmund 2:__ A user can delete all conversations and attachments through the Conversations and Attachments option in the user menu.

__Sigmund 3:__ A user can delete all conversations and attachments through thge Data & Privacy option in Settings.


## What does Sigmund do with user data?

Nothing. User data is stored solely for the purpose of providing the intended service (i.e. question answering).


# Terms of use

## Fair use

See [Fair use](/fair-use).


## Availability

As electronic services are subject to interruption or breakdown, access to  Sigmund is provided on an “as is” and “as available” basis only.


## Communication of changes

We will make a reasonable effort to notify users in advance of any changes related to availability, terms of use, or privacy and ethics. However, we cannot guarantee this. Specifically, for security, technical, maintenance, legal or regulatory reasons, or due to any breach of the terms of use, we may withdraw this service at any time and without advance notice, or impose restrictions on the use of Sigmund. If such changes negatively impact user experience, users will be offered a refund for the remaining period (after the change) of their subscription.


## Limitation of liability

It is your own responsibility to ensure that your use of Sigmund complies with all relevant regulations, which includes (but may not be limited to) regulations of the European Union, regulations of The Netherlands, and regulations of the location where the user is based.

We are not liable for any losses, damages, claims and expenses whatsoever that result from using Sigmund.


## Abusive and illegal content

Abusive accounts will be suspended without advance notice. Here, ‘abuse’ includes (but is not limited to) generation of illegal material.


## Subscriptions and payments

Subscriptions and payments are handled through Stripe. If the monthly subscription fee changes, you will be notified in advance. You can cancel your subscription at any time, in which case the subscription ends at the end of the next billing cycle. To cancel your subsription, log into SigmundAI, and then go to Menu → Manage subscription. The menu is located in the message box at the bottom of the page.

Extra credits do not expire. They are valid for as long as Sigmund exists and uses the current system of fair use in combination with extra credit. When Sigmund stops its service, or stops using the current system of fair use in combination with extra credit, remaining extra credits will not be refunded.


## Who runs Sigmund?

Sigmund is a product of CogSci (KvK 67290965), which is registered in The Netherlands. You can reach us by email at <a href="mailto:professional@cogsci.nl">professional@cogsci.nl</a>. 
