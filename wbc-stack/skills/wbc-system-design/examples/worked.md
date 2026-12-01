# Run the notebook decision

The [draft](document/draft.md) proposes local storage and leaves multi-device
editing unresolved. The [inventory](document/inventory.yaml) covers every
passage. The [frame](document/storage-frame.yaml) traces a saved note across a
restart, cites the prototype's data loss, and sets the offline requirement
and maintenance preference. The [assessment](document/storage.yaml) compares a plain file, an
embedded database and a server database against
the same journey and failure. The [source extract](document/sqlite-source.txt)
lets the checker verify the cited passage offline.

Run from the skill directory. Work on a temporary copy to preserve the example.

```sh
work=$(mktemp -d)
cp examples/document/* "$work/"
tool=scripts/decision.py
uv run --no-project --with pyyaml==6.0.3 python "$tool" inventory "$work/draft.md"
uv run --no-project --with pyyaml==6.0.3 python "$tool" frame "$work/draft.md" "$work/inventory.yaml" note-storage
uv run --no-project --with pyyaml==6.0.3 python "$tool" prepare "$work/draft.md" "$work/inventory.yaml" note-storage
uv run --no-project --with pyyaml==6.0.3 python "$tool" gate "$work/draft.md" "$work/inventory.yaml"
uv run --no-project --with pyyaml==6.0.3 python "$tool" gate "$work/draft.md" "$work/inventory.yaml" --final
```

Preparation prints the recommended option, reason, cost, switching condition
and question together. Present these in the user's language. For example:

> I recommend keeping the notes on the laptop for the first release. That
> lets the analyst save work offline without running a server. The cost is
> that two disconnected laptops cannot both confirm changes to the same
> notebook without a conflict policy. Can the first release use one laptop
> per notebook? If two must share, I would compare delayed confirmation with
> conflict-aware sync before committing to storage.

The draft gate succeeds with one open item. The final gate must fail. To
exercise the accepted path, suppose the owner then writes “One laptop per
notebook is sufficient. I approve SQLite for this release.” Retain the actual
reply in the working evidence, update the requirement, switch to
`route: recommend` and remove the pending question.
Set the inventory entry's status to accepted. Give `authority` the basis
`user`, the `for_option` value `embedded-db`, and the reply's locator, snapshot
path and exact quote. Add a `covers.storage` explanation that the owner approves
SQLite for the one-laptop release. Approval of offline operation alone leaves
the storage technology open. Reconcile the document with the outcome, refresh its
inventory, use fresh receipt filenames, then run frame, prepare and the final
gate on that exact document.


If a file and SQLite both meet the maintenance criterion in a different brief,
record what each costs in that project. For example, a team that already uses
SQLite elsewhere might value its existing backup procedure. If the owner has
given no priority between reusing that procedure and avoiding a dependency,
keep the decision open. The assessment could include this comparison once
the frame cites the team's actual backup procedure.

```yaml
tradeoffs:
  plain-file:
    difference: SQLite reuses the tested backup procedure. A file needs a restore drill.
    bearer: The notebook maintainer owns the drill and any new dependency.
    basis: project
    why: Reuse avoids a second restore procedure for this release.
    priority: unresolved
```

Recommend SQLite as the default for recovery. State the extra dependency and
ask whether the release must install without it. If so, prefer the file and
qualify its restore. Present the answer before seeking approval.
