# Bert and Ernie chat profiles

These templates capture the Signal-to-Telegram handoff for two existing Hermes profiles. They live outside the sealed release and use the profile plugin loader. Rendering stages files locally. It does not restart either service or contact any chat.

## Requirements

Ernie needs an owner-only Signal DM, a configured Signal home channel, a trusted local API, and permission to post to the shared Telegram group. Keep the existing document screening workflow and require the owner's approval for each release. Both cells need the persona orchestration plugin with Telegram group bot messages set to `mentions_only`. This checks mentions before the gateway strips them and blocks reply chains. Keep the group and sender allowlists in the private profiles.

## Render and apply

Create a private JSON file outside the checkout using your real values in place of these synthetic ones.

```json
{"owner":"Alex","telegram_dm":"alex_test","group_id":"-12345","bot_suffix":"_bot"}
```

The bot handle is `@bert` followed by the suffix. The owner is a single alphabetic first name. Its lowercase form prefixes the two DM target names. The Telegram DM must already resolve to the intended account. Supply no credentials.

```sh
python3 profile-templates/ik-chat/render.py /private/identity.json /private/new-staging-directory
```

1. Confirm the current release, profile, service health and idle state on each host. Save private copies of affected files and back up session state with SQLite's backup API. Check the copies before switching.
2. Copy the rendered Ernie plugin and skill directories to the corresponding paths under the primary profile. Merge each `config.merge.yaml` into that cell's existing configuration. Merge nested keys, append missing entries to `plugins.enabled` and `skills.disabled`, and prepend the chat toolset to `platform_toolsets.api_server` once. Replace the Signal and Telegram toolset lists. Keep all other settings. The 65,536-token limit must also match the local model server.
3. Use the `SOUL.fragment.md` lines to replace the corresponding handoff, document and group rules. Add the diagnostic rule once. Preserve unrelated instructions. In particular, remove obsolete directions to use the shell for chat sends.
4. With each gateway idle and stopped, use its `SessionStore.reset_session` for the other bot's sender-specific group route only. Preserve the old session ID and transcript. Start the gateway and verify the new PID and connected platforms. A group reset by the human participant affects a different session.
5. From the owner's Signal DM, ask Bert in the Telegram group to reply exactly with a new quoted phrase. Verify one confirmed group send, the exact reply in Telegram, and the reply-chain skip. Check that the Signal confirmation follows the send. A transport receipt alone does not establish that Bert replied.

If verification fails, stop the affected service, restore the prior profile files and restart. Reconcile any new traffic before reverting a session route. Never overwrite newer messages with an old database snapshot.

## Behavior and limits

The plugin exposes `send_to_chat` to the model and accepts one dispatch attempt per recognized turn. For supported explicit requests it builds the outgoing text from the current request. Other wording has a conservative vocabulary check and may need clarification. This check does not replace privacy review. The plugin checks transport results before confirming submission. On an uncertain outcome check the destination before retrying.

Self-diagnosis reads gateway status and up to 60 recent Signal user and tool records. It reports receipt status without returning message bodies or raw logs. It cannot verify the recipient's response. The profile limits tool output and retained messages, disables intermediate Telegram replies and keeps the context window unchanged.

Run `scripts/run_tests.sh tests/test_ik_chat_profile.py` for the offline handoff and diagnostic tests.
