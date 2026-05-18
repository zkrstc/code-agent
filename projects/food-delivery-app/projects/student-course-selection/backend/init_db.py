from app import app, db
from models import Student, Course

with app.app_context():
    db.create_all()
    
    # Add sample courses if none exist
    if Course.query.count() == 0:
        courses = [
            Course(
                code='CS101',
                name='Introduction to Computer Science',
                description='Learn the fundamentals of programming and computer science concepts.',
                credits=3,
                instructor='Dr. Smith',
                capacity=30,
                schedule='Mon/Wed/Fri 9:00-10:00 AM'
            ),
            Course(
                code='MATH201',
                name='Calculus II',
                description='Advanced calculus topics including integration and series.',
                credits=4,
                instructor='Prof. Johnson',
                capacity=25,
                schedule='Tue/Thu 10:30-12:00 PM'
            ),
            Course(
                code='ENG150',
                name='Academic Writing',
                description='Develop critical writing skills for academic success.',
                credits=3,
                instructor='Dr. Williams',
                capacity=20,
                schedule='Mon/Wed 2:00-3:30 PM'
            ),
            Course(
                code='PHYS110',
                name='Physics I',
                description='Introduction to mechanics, motion, and energy.',
                credits=4,
                instructor='Dr. Brown',
                capacity=28,
                schedule='Tue/Thu 8:00-9:30 AM'
            ),
            Course(
                code='CHEM101',
                name='General Chemistry',
                description='Fundamental concepts of chemistry and laboratory techniques.',
                credits=4,
                instructor='Prof. Davis',
                capacity=24,
                schedule='Mon/Wed/Fri 11:00-12:00 PM'
            )
        ]
        
        for course in courses:
            db.session.add(course)
        
        db.session.commit()
        print('Database initialized with sample courses!')
    else:
        print('Database already contains data.')
