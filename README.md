# PrivacyGuard V2

A Python Discord security bot with persistent SQLite settings, slash commands, moderation logging, spam/invite filtering, join-burst alerts, verification role gating, and lockdown mode.


## Setup
1. Create an application at https://discord.com/developers/applications and add a Bot.
2. Enable **Server Members Intent** and **Message Content Intent** under Bot → Privileged Gateway Intents.
3. Invite it using OAuth2 URL Generator with `bot` and `applications.commands` scopes. Grant View Channels, Send Messages, Manage Messages, Moderate Members, Manage Roles, and Read Message History as needed. Place the bot's role above the verification role.
4. Extract this folder and open a terminal inside it.
5. Install dependencies: `python -m pip install -r requirements.txt`
6. Copy `.env.example` to `.env` and paste the bot token into `DISCORD_TOKEN`.
7. Start it: `python bot.py`

## Slash commands
- `/privacy_setup channel` — choose security log channel.
- `/privacy_status` — view enabled modules.
- `/shield_toggle module enabled` — toggle anti-spam, anti-invite, raid alerts, or verification.
- `/shield_verify_setup role` — configure the unverified-member role and enable verification gating.
- `/shield_panel` — post a verification panel.
- `/shield_lockdown` and `/privacy_unlock` — toggle emergency message filtering.
- `/shield_warn member reason` and `/shield_warnings member` — record and review warnings.

## Important notes
- This is self-hosted source code, not a hosted service. Keep the bot process running on a host to keep the bot online.
- Never share your bot token. If it is exposed, reset it in the Developer Portal.
- PrivacyGuard's filters are intentionally conservative but can still need tuning for your community. Test in a private server first.
- Lockdown removes ordinary users' new messages while enabled; it does not change channel permission overwrites.
- Raid detection alerts moderators; it does not mass-ban new members.
- Verification is a simple button/role gate, not advanced CAPTCHA or account-age screening.

Privacy Policy – PrivacyGuard 

Last updated: 28 December 2026

1. Introduction

PrivacyGuard is a Discord security and moderation bot designed to help Discord server administrators protect their communities.

We respect user privacy and aim to collect only the information necessary to provide the Bot’s services.

2. Information We Collect

Depending on the features enabled, PrivacyGuard V2 may collect and process:

* Discord user IDs.
* Discord server IDs.
* Discord channel IDs.
* Moderation activity and security event records.
* Bot configuration and server settings.
* Information required to investigate security incidents.

We do not intentionally collect passwords or payment card details.

3. How We Use Information

Information may be used to:

* Provide server security and moderation features.
* Detect suspicious activity.
* Record moderation actions.
* Maintain server configurations.
* Prevent abuse and misuse of the Bot.
* Improve reliability and security.

4. Data Storage and Security

Information is stored only where necessary for the Bot’s operation.

We take reasonable measures to protect stored information against unauthorised access, alteration or disclosure.

However, no online service can guarantee complete security.

5. Sharing Information

We do not sell personal information.

Information is not shared with third parties except where necessary to operate the Bot, comply with legal obligations or protect the service and its users.

Discord’s own privacy policy also applies to information processed by Discord.

6. Data Retention and Deletion

Information is retained only for as long as reasonably necessary for the purposes described in this policy.

Users or server administrators can request deletion of applicable stored information by contacting the Bot’s support team.

7. Children’s Privacy

PrivacyGuard V2 is not designed to collect personal information from children independently. We do not knowingly request unnecessary personal information from minors.

8. Third-Party Services

PrivacyGuard V2 operates through the Discord platform and is subject to Discord’s applicable terms and privacy practices.

We are not responsible for the privacy practices of third-party services.

9. Changes to This Policy

We may update this Privacy Policy when features, services or legal requirements change.

Any updated version will be published at the same policy URL.

10. Contact

For privacy questions, data requests or concerns regarding PrivacyGuard V2, please contact:

Developer: PrivacyGuard Team

Contact:Create a ticket at https://discord.gg/kQhgWpKfc

⸻

By using PrivacyGuard you acknowledge that you have had the opportunity to review this Privacy Policy.


Terms of Service – PrivacyGuard

Last updated: 28 December 2026

1. Acceptance of Terms

By inviting, accessing or using PrivacyGuard (“the Bot”), you agree to these Terms of Service.

If you do not agree with these terms, you should stop using the Bot.

2. Description of Service

PrivacyGuard is a Discord security and moderation bot designed to help server owners and administrators protect their communities.

Features may include:

* Automated moderation.
* Server security monitoring.
* Anti-spam protection.
* Suspicious activity detection.
* Moderation tools.
* Security notifications and logging.
* Server protection configurations.

Features may change, be added or removed over time.

3. Acceptable Use

You agree not to:

* Use the Bot to harass, threaten or target individuals.
* Attempt to exploit, disrupt or damage the Bot.
* Reverse engineer or abuse the service.
* Use the Bot for unlawful activities.
* Intentionally bypass security restrictions.
* Use the Bot to collect information unlawfully.
* Abuse moderation features against other users.

4. Server Administrator Responsibilities

Server owners and administrators are responsible for:

* Configuring the Bot appropriately.
* Setting suitable moderation permissions.
* Ensuring moderation actions are fair.
* Following Discord’s Terms of Service and Community Guidelines.
* Ensuring their use of the Bot complies with applicable laws.

PrivacyGuard does not guarantee that every harmful message, account or security threat will be detected.

5. Availability and Reliability

We aim to keep PrivacyGuard operational and reliable.

However, we do not guarantee uninterrupted availability.

The Bot may occasionally experience:

* Maintenance.
* Technical difficulties.
* Downtime.
* Feature changes.
* Temporary service interruptions.

6. Limitation of Liability

To the extent permitted by applicable law, PrivacyGuard and its developers are not responsible for:

* Server damage caused by incorrect configuration.
* Missed moderation events.
* Discord platform outages.
* Loss of server data.
* Actions taken by server administrators.
* Misuse of the Bot by third parties.

Nothing in these terms excludes liability that cannot legally be excluded.

7. Suspension and Termination

We reserve the right to restrict or discontinue access to PrivacyGuard where necessary, particularly in cases involving abuse, security threats or violations of these Terms.

Server administrators may remove the Bot from their servers at any time.

8. Intellectual Property

PrivacyGuard, including its branding, original code and associated materials, belongs to its respective developers unless otherwise stated.

You may not copy, redistribute or commercially exploit protected materials without appropriate permission.

9. Third-Party Services

PrivacyGuard operates through Discord.

Your use of Discord remains subject to Discord’s own Terms of Service, policies and guidelines.

We are not responsible for changes or interruptions to third-party platforms.

10. Changes to These Terms

We may update these Terms of Service when necessary.

Updated terms will be published at the official Terms of Service URL.

Continued use of the Bot after changes take effect constitutes acceptance where permitted by applicable law.

11. Governing Law

These Terms are governed by the laws applicable in Northern Ireland, subject to any mandatory consumer protections that apply.

12. Contact Information

For questions, support or concerns regarding these Terms, contact:

Developer: PrivacyGuard Team


⸻

By using PrivacyGuard, you acknowledge that you have read and understood these Terms of Service.
