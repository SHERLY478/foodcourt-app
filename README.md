# FoodEsa

A desktop food ordering app for the Unesa campus canteen, sized like a phone
screen (390 x 720). Built with Python and CustomTkinter for the 2026 Basic
Programming course project.

## Features

- **Buyers:** search menus, order, choose a pickup time, cancel unpaid orders,
  pay (simulated QRIS), save a receipt, and rate completed orders.
- **Guests:** order with just a name and phone number. Guest orders can only be
  viewed during the same session, so finish payment before logging out or
  closing the app.
- **Sellers:** accept or reject orders, update order status, add, edit, and
  delete menu items, rename the outlet, change password, and view sales
  summaries.
- **Admin:** view overall and per-outlet sales, see registered buyers, reset
  buyer passwords, and change the admin password.

## Running the app

```
pip install -r requirements.txt
python main.py
```

Windows is recommended so that fonts and food icons display as designed.

## Accounts

- Students register with their NIM (11 digits).
- Lecturers register with their NIDN or NIP (10 or 18 digits).
- Buyer passwords are exactly 6 characters.
- Seller (K01-K10) and admin accounts are pre-created. Contact the developer
  for demo passwords.

## Project structure

```
main.py       main window and page navigation
widgets.py    shared UI components
core/         config, models, storage, security, images
pages/        auth, buyer, seller, and admin pages
data/         app data (JSON and CSV)
gambar/       menu photos
```

## Note

This is a practice project: payments are simulated and data is stored in local
files.