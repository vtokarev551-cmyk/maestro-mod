# MAESTRO MOD

An unofficial, personal Android client based on the open-source Telegram for Android project.

## Project rules
- Keep Telegram's existing account, chats, groups, channels, messages and supported features.
- MAESTRO MOD is an unofficial client; it is not operated or endorsed by Telegram.
- Branding and visual customizations must not pretend local-only decorations were sent to other users.
- Gifts, Stars, Premium and other server-side features remain subject to Telegram's own rules and account permissions.
- Never ask users to send login codes, passwords, session files, API hashes or other credentials to the project maintainers.

## Build
GitHub Actions checks out the official Telegram Android source (including its submodules), applies the MAESTRO MOD app label, and builds a debug APK. The workflow also publishes the exact patched source tree as an artifact so the corresponding source can be inspected.

The first build is a technical baseline. It does not mean all planned visual features have been implemented.

## Upstream and license
The upstream Android client is published by Telegram under GNU GPL v2 or later:
https://github.com/TelegramMessenger/Telegram-Android

This project must preserve the upstream license and notices and publish the corresponding modified source for every distributed build. See the upstream LICENSE file in the source archive.

Telegram's developer requirements and API terms:
https://core.telegram.org/api/obtaining_api_id

MAESTRO MOD is an unofficial name and uses its own branding; it must not use Telegram's official logo or imply endorsement.
