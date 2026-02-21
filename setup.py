import os

# Loyiha tuzilmasi
structure = {
    "api": ["index.py"],
    "templates": ["index.html", "login.html", "register.html", "dashboard.html"],
    "static": [],
    "": ["vercel.json", "requirements.txt"]
}

def create_structure():
    base_path = os.getcwd()
    
    for folder, files in structure.items():
        # Papka yaratish
        dir_path = os.path.join(base_path, folder)
        if not os.path.exists(dir_path):
            os.makedirs(dir_path)
            print(f"✅ Papka yaratildi: {folder if folder else 'Root'}")
        
        # Fayllarni yaratish
        for file in files:
            file_path = os.path.join(dir_path, file)
            if not os.path.exists(file_path):
                with open(file_path, "w", encoding="utf-8") as f:
                    # Fayl turiga qarab ichiga boshlang'ich kod yozish
                    if file == "requirements.txt":
                        f.write("flask\nflask-sqlalchemy\nflask-login\nwerkzeug")
                    elif file == "vercel.json":
                        f.write('{\n  "version": 2,\n  "builds": [{"src": "api/index.py", "use": "@vercel/python"}],\n  "routes": [{"src": "/(.*)", "dest": "api/index.py"}]\n}')
                    elif file == "index.py":
                        f.write("# Flask backend kodi shu yerda bo'ladi...")
                    else:
                        f.write(f"")
                print(f"   📄 Fayl yaratildi: {file}")

if __name__ == "__main__":
    print("🚀 Cloud Storage loyihasini tayyorlash boshlandi...\n")
    create_structure()
    print("\n✨ Barcha papka va fayllar tayyor! Endi ichiga kodlarni joylashtirishingiz mumkin.")