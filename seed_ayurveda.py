import sqlite3

def seed_ayurveda():
    # List of Ayurveda treatments to insert
    treatments = [
        ("Panchakarma", "A comprehensive detoxification therapy that cleanses the body of toxins and restores balance using five purification methods.", "https://images.unsplash.com/photo-1544161515-4ab6ce6db874?auto=format&fit=crop&q=80"),
        ("Shirodhara", "A deeply relaxing therapy involving the pouring of warm herbal oil on the forehead to relieve stress, anxiety, and insomnia.", "https://images.unsplash.com/photo-1519823551278-64ac92734fb1?auto=format&fit=crop&q=80"),
        ("Nadi Pariksha", "An ancient Ayurvedic technique of diagnosis through pulse reading to determine the body's constitution and health status.", "https://images.unsplash.com/photo-1576091160399-112ba8d25d1d?auto=format&fit=crop&q=80"),
        ("Abhyanga", "A full-body massage with warm herbal oils that improves circulation, drains lymphatics, and promotes deep relaxation.", "https://images.unsplash.com/photo-1600618528240-fb9fc964b853?auto=format&fit=crop&q=80"),
        ("Kati Vasti", "A specialized therapy for lower back pain using warm medicated oil retained on the back within a herbal dough ring.", "https://images.unsplash.com/photo-1544161515-4ab6ce6db874?auto=format&fit=crop&q=80")
    ]

    conn = sqlite3.connect('hospital.db')
    cursor = conn.cursor()

    print("Seeding Ayurveda treatments...")
    for title, desc, img in treatments:
        # Check if treatment already exists to prevent duplicates
        cursor.execute("SELECT id FROM services WHERE title = ?", (title,))
        if not cursor.fetchone():
            cursor.execute("INSERT INTO services (title, description, image_url) VALUES (?, ?, ?)", (title, desc, img))
            print(f"Added: {title}")
        else:
            print(f"Skipped: {title} (Already exists)")

    conn.commit()
    conn.close()
    print("Ayurveda seeding complete.")

if __name__ == "__main__":
    seed_ayurveda()