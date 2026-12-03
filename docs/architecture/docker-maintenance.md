# Disposable Docker resources

## Project cleanup on a shared Docker daemon

1. Select the Docker context and check the associated Paperclip runs. Record the
   project, fixture, unique run and full Docker IDs. Use the ownership label
   `org.just-ai.project=just-ai` and an explicit
   `org.just-ai.lifecycle=ephemeral` label for disposable builds and fixtures.
   Preserve deployments, shared bases, persistent volumes and required image pins.
2. Inventory containers in every state. Remove only verified disposable
   containers whose owning run has ended. A running container needs an operator
   decision after checking service use and persistent data. Use a full container
   ID and verify absence. A timeout or hard kill requires a fresh inventory.
3. Preview superseded images. Include every current, rollback, qualification or
   cross-worktree image pin with repeated `--keep` arguments. The tool checks
   every container reference, including created and exited containers, and
   preserves unknown aliases, retained labels and images younger than 48 hours.
   An unresolved pin or Docker error stops the operation.
4. Use the same context, age limit and pins and pass each reviewed full ID
   individually. The tool rechecks eligibility and deletes by exact ID without
   force or parent pruning. For old unlabeled images, require independent build
   provenance and ownership evidence before exact-ID operator removal.
5. Verify retained resources and record deleted IDs, unresolved resources,
   smoke results and a recovery owner in the Paperclip issue. Use the same
   recovery rule when a fixture is interrupted. Shared Docker maintenance
   must not invoke daemon-wide pruning.

```sh
python3 agent/tools/docker_image_cleanup.py --context desktop-linux
python3 agent/tools/docker_image_cleanup.py --context desktop-linux --keep "$retained_image" --delete "$full_image_id"
```

Omit `--keep` only when no additional pin applies. Use the disposable lifecycle
label only on resources you intend to remove. Label a retained image
`org.just-ai.retention=keep` or leave its disposable lifecycle unset.
