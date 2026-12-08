import base64, uuid, requests
from datetime import datetime
from django.conf import settings


def phone254(p):
    p = p.strip().replace("+", "").replace(" ", "")
    if p.startswith("0"):
        p = "254" + p[1:]
    return p


def _token(c):
    r = requests.get(f"{c['BASE_URL']}/oauth/v1/generate?grant_type=client_credentials",
                     auth=(c["KEY"], c["SECRET"]), timeout=30)
    r.raise_for_status()
    return r.json()["access_token"]


def _password(c):
    ts = datetime.now().strftime("%Y%m%d%H%M%S")
    pw = base64.b64encode(f"{c['SHORTCODE']}{c['PASSKEY']}{ts}".encode()).decode()
    return ts, pw


def stk_push(phone, amount, reference):
    c = settings.MPESA
    if c["SIMULATE"]:
        return {"ResponseCode": "0", "CheckoutRequestID": "SIM-" + uuid.uuid4().hex[:12], "simulated": True}
    ts, pw = _password(c)
    payload = {"BusinessShortCode": c["SHORTCODE"], "Password": pw, "Timestamp": ts,
               "TransactionType": "CustomerPayBillOnline", "Amount": int(amount),
               "PartyA": phone254(phone), "PartyB": c["SHORTCODE"], "PhoneNumber": phone254(phone),
               "CallBackURL": c["CALLBACK_URL"], "AccountReference": reference,
               "TransactionDesc": "MkulimaConnect order"}
    r = requests.post(f"{c['BASE_URL']}/mpesa/stkpush/v1/processrequest", json=payload,
                      headers={"Authorization": f"Bearer {_token(c)}"}, timeout=30)
    return r.json()


def stk_query(checkout_request_id):
    """Ask Safaricom directly whether an STK Push was paid."""
    c = settings.MPESA
    ts, pw = _password(c)
    payload = {"BusinessShortCode": c["SHORTCODE"], "Password": pw, "Timestamp": ts,
               "CheckoutRequestID": checkout_request_id}
    r = requests.post(f"{c['BASE_URL']}/mpesa/stkpushquery/v1/query", json=payload,
                      headers={"Authorization": f"Bearer {_token(c)}"}, timeout=30)
    return r.json()