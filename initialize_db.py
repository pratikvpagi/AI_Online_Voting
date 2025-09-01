from app import app, db, Admin, Constituency, Candidate, Voter
import random
import string
from faker import Faker

# Use Indian names
fake = Faker('en_IN')

def generate_voter_id(name, length=8):
    letters = ''.join(filter(str.isalpha, name.upper().replace(" ", "")))
    prefix = letters[:3] if len(letters) >= 3 else letters.ljust(3, 'X')
    suffix = ''.join(random.choice(string.digits) for _ in range(length - 3))
    voter_id = prefix + suffix
    print(f"Generated Voter ID: {voter_id} for {name}")
    return voter_id

def init_test_data():
    print("Initializing test data...")

    with app.app_context():
        db.drop_all()
        db.create_all()

        # Create admin user
        admin = Admin(username='admin', password='admin123')
        db.session.add(admin)

        # Add North Karnataka + Bangalore constituencies
        constituency_names = [
            "Tumkur District",
            "Bangalore North",
            "Bangalore Central",
            "Dharwad",
            "Belagavi",
            "Bagalkot",
            "Vijayapura",
            "Raichur",
            "Gadag",
            "Ballari"
        ]
        constituencies = {}

        for name in constituency_names:
            constituency = Constituency(name=name)
            db.session.add(constituency)
            constituencies[name] = constituency

        db.session.commit()

        # Sample candidate data with 5 candidates per constituency
        candidates_data = {
            "Tumkur District": [
                {"name": "G. S. Basavaraj", "party": "BJP"},
                {"name": "S P Muddahanumegowda", "party": "INC"},
                {"name": "A. R. Srinivas", "party": "JDS"},
                {"name": "G. R. Suryanarayana", "party": "BSP"},
                {"name": "R. S. Manjunath", "party": "AAP"}
            ],
            "Bangalore North": [
                {"name": "Shobha Karandlaje", "party": "BJP"},
                {"name": "M.V. Rajeev Gowda", "party": "INC"},
                {"name": "K. R. Niranjan", "party": "JDS"},
                {"name": "P. S. Murthy", "party": "BSP"},
                {"name": "V. G. Kumar", "party": "AAP"}
            ],
            "Dharwad": [
                {"name": "Pralhad Joshi", "party": "BJP"},
                {"name": "Vinay Kulkarni", "party": "INC"},
                {"name": "S. R. Patil", "party": "JDS"},
                {"name": "B. M. Patil", "party": "BSP"},
                {"name": "R. V. Jadhav", "party": "AAP"}
            ],
            "Belagavi": [
                {"name": "Mangala Suresh Angadi", "party": "BJP"},
                {"name": "Satish Jarkiholi", "party": "INC"},
                {"name": "D. R. Patil", "party": "JDS"},
                {"name": "M. V. Nargund", "party": "BSP"},
                {"name": "R. S. Patil", "party": "AAP"}
            ],
            "Bagalkot": [
                {"name": "P. C. Gaddigoudar", "party": "BJP"},
                {"name": "Veena Kashappanavar", "party": "INC"},
                {"name": "T. R. Patil", "party": "JDS"},
                {"name": "G. M. Patel", "party": "BSP"},
                {"name": "R. K. Shetty", "party": "AAP"}
            ],
            "Vijayapura": [
                {"name": "K. B. Shivaprasad", "party": "BJP"},
                {"name": "C. M. Prakash", "party": "INC"},
                {"name": "B. L. Patil", "party": "JDS"},
                {"name": "S. V. Kulkarni", "party": "BSP"},
                {"name": "R. G. Naik", "party": "AAP"}
            ],
            "Raichur": [
                {"name": "Shivaji Yadav", "party": "BJP"},
                {"name": "Mohammad Haris", "party": "INC"},
                {"name": "R. V. Keshav", "party": "JDS"},
                {"name": "R. G. Bhuvaneshwar", "party": "BSP"},
                {"name": "S. A. Iqbal", "party": "AAP"}
            ],
            "Gadag": [
                {"name": "S. R. Suryanarayana", "party": "BJP"},
                {"name": "M. R. Kiran", "party": "INC"},
                {"name": "K. P. Madan", "party": "JDS"},
                {"name": "R. M. Joshi", "party": "BSP"},
                {"name": "V. S. Balakrishna", "party": "AAP"}
            ],
            "Ballari": [
                {"name": "B. S. Yeddyurappa", "party": "BJP"},
                {"name": "M. C. Jadhav", "party": "INC"},
                {"name": "R. S. Karthik", "party": "JDS"},
                {"name": "V. R. Manjunath", "party": "BSP"},
                {"name": "D. R. Muni", "party": "AAP"}
            ],
        }

        for cname, candidates in candidates_data.items():
            for candidate_info in candidates:
                candidate = Candidate(
                    name=candidate_info["name"],
                    party=candidate_info["party"],
                    constituency_id=constituencies[cname].id
                )
                db.session.add(candidate)

        # Generate Indian voters using Faker with 'en_IN'
        for cname, constituency in constituencies.items():
            for _ in range(20):
                voter_name = fake.name()
                voter = Voter(
                    name=voter_name,
                    voter_id=generate_voter_id(voter_name),
                    constituency_id=constituency.id,
                    voted=False
                )
                db.session.add(voter)

        db.session.commit()
        print("Test data initialized successfully!")

if __name__ == "__main__":
    init_test_data()
