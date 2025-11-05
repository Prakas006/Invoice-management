import os
import django
import sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'billing_site.settings')
django.setup()

from billing.models import Bill
from billing.views import bill_pdf
from django.test import RequestFactory

b = Bill.objects.order_by('pk').first()
if not b:
    print('No Bill found in DB')
    raise SystemExit(1)

factory = RequestFactory()
req = factory.get(f'/bills/{b.pk}/pdf/')
# provide build_absolute_uri used in view
req.build_absolute_uri = lambda path='': f'http://127.0.0.1:8000{path}'

resp = bill_pdf(req, b.pk)

out_path = os.path.join(os.path.dirname(__file__), '..', f'bill-{b.pk}-fromview.pdf')
out_path = os.path.abspath(out_path)
with open(out_path, 'wb') as f:
    f.write(resp.content)

print('Saved PDF to', out_path)
