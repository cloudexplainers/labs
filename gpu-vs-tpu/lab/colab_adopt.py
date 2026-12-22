"""Give a Colab session whose create call timed out its local name back: the CLI's own reconcile step
(client.assign: same request ID -> the existing assignment). Never asks for a new machine.
usage: adopt.py <request-uuid> <name> <--gpu|--tpu> <type>"""
import sys, uuid, types
import colab_cli.client as client, colab_cli.commands.session as session
from colab_cli.cli import main
rid = uuid.UUID(sys.argv[1])
session.uuid = types.SimpleNamespace(uuid4=lambda: rid, UUID=uuid.UUID)
def no_new(self, *a, **k): raise SystemExit("adopt: the server has no machine for this request ID; nothing requested")
for c in vars(client).values():
    if isinstance(c, type) and "_post_assignment" in vars(c): c._post_assignment = no_new
sys.argv = ["colab", "new", "-s", sys.argv[2], sys.argv[3], sys.argv[4]]
sys.exit(main())
