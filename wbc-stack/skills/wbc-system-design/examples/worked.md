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
path and exact quote. Reconcile the document with the outcome, refresh its
inventory, use fresh receipt filenames, then run frame, prepare and the final
gate on that exact document.
