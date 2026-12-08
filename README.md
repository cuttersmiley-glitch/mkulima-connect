# MkulimaConnect – Farm-to-Market Platform

Farmers in Kisii list produce; buyers order directly and pay with M-Pesa (no middlemen).

**Live app:** https://dashboard.render.com/static/srv-dc9uuj59el5s73fmedk0
**API docs:** https://dashboard.render.com/web/srv-dc9tthbm8hqs739m3uvg
**Author:** Meshack kemboi

## Features
- Farmer and buyer accounts (JWT login), unique phone and email per member
- Farmers add, edit and delete produce with photos; buyers search and filter by crop and location
- Cart, pickup or delivery at checkout, M-Pesa STK Push payment with callback confirmation
- Farmer dashboard (earnings, paid orders, delivery details); buyer order history
- Profile page (edit details, photo, change password) and forgot-password by email
- Django admin with filters and a 4% platform fee per paid order

## Tech stack
React, Bootstrap, Django, Django REST Framework, PostgreSQL, M-Pesa Daraja API, Cloudinary, Brevo, Git/GitHub, Render

## Run locally
Backend: `cd backend`, create a venv, `pip install -r requirements.txt`, `python manage.py migrate`, `python manage.py runserver`
Frontend: `cd frontend`, `npm install`, `npm run dev` (open http://localhost:5173)

Environment variables (never commit real keys): see `backend/.env.example`.
M-Pesa runs in simulation by default (`MPESA_SIMULATE=1`); set Daraja keys and `MPESA_SIMULATE=0` for the sandbox.

## Future development
PWA / mobile app, SMS alerts to farmers, ratings and reviews, price trend charts, B2C payouts to farmers, expansion to other counties.