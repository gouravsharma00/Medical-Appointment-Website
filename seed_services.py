import sqlite3

# Data Structure: (Title, Description, Image Generation Prompt)
diseases_data = [
    (
        "Cervical Spondylosis",
        "A degenerative condition affecting neck vertebrae causing pain and stiffness. We use Greeva Basti and cervical traction to restore flexibility.",
        "Hyper-realistic medical 3D render of the cervical spine (neck) showing vertebral disc degeneration, cross-section view, clean clinical white background, soft studio lighting, 8k resolution, anatomical accuracy."
    ),
    (
        "Lumbar Spondylosis",
        "Age-related wear of spinal disks in the lower back leading to chronic pain. Treatments include Kati Basti and herbal steam therapy to alleviate pressure.",
        "Detailed anatomical illustration of the lower lumbar spine showing bone spurs and disc thinning, medical blue and white color palette, high definition, 8k, photorealistic style."
    ),
    (
        "Osteoarthritis (Knee Pain)",
        "A joint disorder where protective cartilage wears down over time. We utilize Janu Basti and therapeutic ultrasound to improve joint mobility.",
        "Close-up medical visualization of a human knee joint showing worn cartilage and bone friction, educational cross-section, realistic textures, 8k, sharp focus, clinical aesthetic."
    ),
    (
        "Frozen Shoulder",
        "Stiffness and pain in the shoulder joint that restricts range of motion. We use Nasyam and gentle mobilization techniques to unlock the shoulder capsule.",
        "Medical illustration of the human shoulder joint capsule showing inflammation and tightness (adhesive capsulitis), highlighted in soft red, translucent muscle layers, 8k, professional medical style."
    ),
    (
        "Sciatica",
        "Pain radiating along the sciatic nerve from the lower back down the leg. Therapy includes deep tissue massage and Ayurvedic basti to relieve nerve compression.",
        "Full-body anatomical silhouette showing the sciatic nerve path glowing yellow from lower back down the leg, nervous system highlight, clean background, 8k, high-tech medical visualization."
    ),
    (
        "Slip Disc (Herniated Disc)",
        "Occurs when the soft center of a spinal disc pushes through a crack in the casing. We focus on Meru Chikitsa and spinal decompression to reduce protrusion naturally.",
        "3D medical render of a herniated spinal disc compressing a spinal nerve root, macro view, detailed texture of the nucleus pulposus, clinical lighting, 8k, photorealistic."
    ),
    (
        "Tennis Elbow",
        "Irritation of the tissue connecting the forearm muscle to the elbow. Treatment involves Agnikarma and myofascial release to heal the tendon.",
        "Anatomical illustration of the elbow joint highlighting the lateral epicondyle tendon with inflammation, muscular detail, white background, 8k, medical textbook style."
    ),
    (
        "Plantar Fasciitis",
        "Inflammation of the tissue connecting the heel bone to the toes. We use Valuka Sweda and taping techniques to relieve heel pain effectively.",
        "Realistic medical illustration of the human foot anatomy showing the plantar fascia ligament, inflamed area highlighted, side profile view, 8k, clinical aesthetic."
    ),
    (
        "Paralysis / Stroke Rehab",
        "Rehabilitation for loss of muscle function following a neurological injury. Our protocol integrates Pizhichil oil baths and neuromuscular re-education to restore function.",
        "Conceptual medical art representing stroke rehabilitation, showing a human brain with neural pathways reconnecting to limb muscles, blue glowing connections, 8k, futuristic medical style."
    ),
    (
        "Migraine & Headaches",
        "Severe recurring headaches often accompanied by sensitivity to light. Therapies include Shirodhara and cranial massage to calm the nervous system.",
        "Artistic medical profile of a human head showing vascular dilation in the brain associated with migraine, soothing blue gradient background, 8k, detailed and clean."
    ),
    (
        "Parkinson's Disease",
        "A progressive nervous system disorder affecting movement and causing tremors. We provide supportive care through Abhyanga and Rasayana therapy to manage symptoms.",
        "Microscopic medical visualization of neurons and dopamine neurotransmitters, synaptic gap, scientific accuracy, depth of field, 8k, high resolution."
    ),
    (
        "Rheumatoid Arthritis",
        "An autoimmune disorder causing painful swelling and bone erosion in joints. Management includes Virechana and anti-inflammatory herbal packs to reduce flare-ups.",
        "Medical illustration of human hands showing joint inflammation and swelling, thermal imaging style overlay indicating heat/inflammation, 8k, realistic."
    ),
    (
        "Psoriasis & Skin Issues",
        "Chronic autoimmune skin diseases that speed up the growth cycle of skin cells. Treatment focuses on Takradhara and blood purification therapies to soothe the skin.",
        "Close-up macro shot of skin texture showing a psoriasis plaque, split screen comparison with healthy skin, dermatological medical style, 8k, high detail."
    ),
    (
        "Varicose Veins",
        "Enlarged, twisted veins appearing most commonly in the legs. We use Siravyadha and herbal applications to improve circulation and reduce visibility.",
        "Realistic medical illustration of human legs showing twisted varicose veins, anatomical view of the venous valves, clean background, 8k, educational."
    ),
    (
        "Digestive Disorders (IBS)",
        "A disorder affecting the large intestine causing cramping and irregular bowel habits. We employ Panchakarma detox and dietary adjustments to restore gut health.",
        "3D medical render of the human digestive system focusing on the large intestine (colon), clean and modern medical style, soft lighting, 8k, anatomical accuracy."
    ),
    (
        "Sports Injuries",
        "Injuries like sprains and strains occurring during physical activity. Our recovery plan includes Marmachikitsa and functional rehabilitation to ensure rapid healing.",
        "Dynamic medical illustration of a runner's leg muscles showing a muscle strain or ligament tear, 'x-ray' vision effect, high energy medical style, 8k, detailed."
    )
]

def seed_db():
    try:
        conn = sqlite3.connect('hospital.db')
        cursor = conn.cursor()
        
        print(f"Seeding {len(diseases_data)} treatments into the 'services' table...")
        
        # Optional: Clear table before seeding to avoid duplicates
        # cursor.execute('DELETE FROM services')
        
        for title, desc, prompt in diseases_data:
            # NOTE: We are inserting the 'prompt' into the 'image_url' column.
            # Since these are not real URLs yet, the images won't load on the site 
            # until you generate them, upload to Cloudinary, and update the DB.
            cursor.execute('''
                INSERT INTO services (title, description, image_url) 
                VALUES (?, ?, ?)
            ''', (title, desc, prompt))
        
        conn.commit()
        conn.close()
        print("Database seeded successfully!")
        print("Next Step: Use the prompts in the 'image_url' column to generate images, then update the records with real Cloudinary URLs.")
        
    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    seed_db()