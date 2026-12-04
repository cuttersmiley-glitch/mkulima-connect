# MkulimaConnect – Farm-to-Market Platform (React + Django + M-Pesa)

## 1. Backend (terminal 1)
```
cd backend
python -m venv venv
venv\Scripts\activate          # Windows  (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
python manage.py makemigrations market
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```
API: http://localhost:8000/api/  ·  Swagger docs: http://localhost:8000/api/docs/  ·  Admin: http://localhost:8000/admin/

## 2. Frontend (terminal 2)
```
cd frontend
npm install
npm run dev
```
Open http://localhost:5173

## 3. Try it
1. Register one **farmer** and one **buyer** (use two browsers or log out between).
2. Farmer: Dashboard → add produce.
3. Buyer: Market → Add to cart → Cart → Pay with M-Pesa.
By default `MPESA_SIMULATE=1`, so payment succeeds instantly without Daraja keys.

## 4. Real M-Pesa (sandbox) – YOUR part
1. Create an app at https://developer.safaricom.co.ke → get Consumer Key & Secret, Lipa Na M-Pesa passkey.
2. Expose your backend publicly (e.g. `ngrok http 8000`) for the callback URL.
3. Set env vars (see backend/.env.example), including `MPESA_SIMULATE=0`, then restart Django.
Never commit real keys to GitHub.

## 5. Deploy (Week 10)
Backend: Render/Railway (set SECRET_KEY, DEBUG=0, ALLOWED_HOSTS, DATABASE_URL, MPESA_*).
Frontend: Vercel/Netlify (set VITE_API_URL to your backend /api URL).
