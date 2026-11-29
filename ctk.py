import customtkinter as ctk

ctk.set_appearance_mode("light")      # "light", "dark", atau "system"
ctk.set_default_color_theme("blue")   # "blue", "dark-blue", atau "green"

app = ctk.CTk()
app.title("Tes CustomTkinter")
app.geometry("400x240")

def tombol_ditekan():
    label.configure(text="Berhasil!")

label = ctk.CTkLabel(app, text="Halo, FoodCourt!", font=("Arial", 20))
label.pack(pady=30)

tombol = ctk.CTkButton(app, text="Klik aku", command=tombol_ditekan)
tombol.pack()

app.mainloop()