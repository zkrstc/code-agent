from flask import Blueprint, request, jsonify
from models import db, Student, Course, Enrollment
from datetime import datetime

api_bp = Blueprint('api', __name__)

@api_bp.route('/courses', methods=['GET'])
def get_courses():
    courses = Course.query.all()
    return jsonify([course.to_dict() for course in courses])

@api_bp.route('/courses/<int:course_id>', methods=['GET'])
def get_course(course_id):
    course = Course.query.get_or_404(course_id)
    return jsonify(course.to_dict())

@api_bp.route('/students', methods=['GET'])
def get_students():
    students = Student.query.all()
    return jsonify([student.to_dict() for student in students])

@api_bp.route('/students', methods=['POST'])
def create_student():
    data = request.get_json()
    
    if not data or not all(k in data for k in ['name', 'email', 'student_id']):
        return jsonify({'error': 'Missing required fields'}), 400
    
    if Student.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already exists'}), 400
    
    if Student.query.filter_by(student_id=data['student_id']).first():
        return jsonify({'error': 'Student ID already exists'}), 400
    
    student = Student(
        name=data['name'],
        email=data['email'],
        student_id=data['student_id']
    )
    
    db.session.add(student)
    db.session.commit()
    
    return jsonify(student.to_dict()), 201

@api_bp.route('/students/<int:student_id>/courses', methods=['GET'])
def get_student_courses(student_id):
    student = Student.query.get_or_404(student_id)
    enrollments = Enrollment.query.filter_by(student_id=student_id).all()
    courses = [enrollment.course.to_dict() for enrollment in enrollments]
    return jsonify(courses)

@api_bp.route('/enroll', methods=['POST'])
def enroll_course():
    data = request.get_json()
    
    if not data or not all(k in data for k in ['student_id', 'course_id']):
        return jsonify({'error': 'Missing required fields'}), 400
    
    student = Student.query.get(data['student_id'])
    course = Course.query.get(data['course_id'])
    
    if not student or not course:
        return jsonify({'error': 'Student or course not found'}), 404
    
    existing_enrollment = Enrollment.query.filter_by(
        student_id=data['student_id'],
        course_id=data['course_id']
    ).first()
    
    if existing_enrollment:
        return jsonify({'error': 'Already enrolled in this course'}), 400
    
    if len(course.enrollments) >= course.capacity:
        return jsonify({'error': 'Course is full'}), 400
    
    enrollment = Enrollment(
        student_id=data['student_id'],
        course_id=data['course_id']
    )
    
    db.session.add(enrollment)
    db.session.commit()
    
    return jsonify(enrollment.to_dict()), 201

@api_bp.route('/drop', methods=['POST'])
def drop_course():
    data = request.get_json()
    
    if not data or not all(k in data for k in ['student_id', 'course_id']):
        return jsonify({'error': 'Missing required fields'}), 400
    
    enrollment = Enrollment.query.filter_by(
        student_id=data['student_id'],
        course_id=data['course_id']
    ).first()
    
    if not enrollment:
        return jsonify({'error': 'Enrollment not found'}), 404
    
    db.session.delete(enrollment)
    db.session.commit()
    
    return jsonify({'message': 'Course dropped successfully'})
