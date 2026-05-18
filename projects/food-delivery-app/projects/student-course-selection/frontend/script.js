const API_BASE = 'http://localhost:5000/api';
let currentStudent = null;

// Initialize
async function init() {
    await loadCourses();
    checkStoredStudent();
    setupSearch();
}

function checkStoredStudent() {
    const stored = localStorage.getItem('currentStudent');
    if (stored) {
        currentStudent = JSON.parse(stored);
        displayStudentInfo();
        loadEnrolledCourses();
    }
}

async function createStudent() {
    const name = document.getElementById('student-name').value.trim();
    const email = document.getElementById('student-email').value.trim();
    const studentId = document.getElementById('student-id').value.trim();

    if (!name || !email || !studentId) {
        showNotification('Please fill all fields', 'error');
        return;
    }

    try {
        const response = await fetch(`${API_BASE}/students`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name, email, student_id: studentId })
        });

        const result = await response.json();
        if (response.ok) {
            currentStudent = result;
            localStorage.setItem('currentStudent', JSON.stringify(result));
            displayStudentInfo();
            loadEnrolledCourses();
            showNotification('Registered successfully!', 'success');
        } else {
            showNotification(result.error || 'Registration failed', 'error');
        }
    } catch (e) {
        showNotification('Network error', 'error');
    }
}

function displayStudentInfo() {
    document.getElementById('student-form').classList.add('hidden');
    document.getElementById('student-info').classList.remove('hidden');
    document.getElementById('display-name').textContent = currentStudent.name;
    document.getElementById('display-email').textContent = currentStudent.email;
    document.getElementById('display-student-id').textContent = currentStudent.student_id;
}

function resetStudent() {
    currentStudent = null;
    localStorage.removeItem('currentStudent');
    document.getElementById('student-form').classList.remove('hidden');
    document.getElementById('student-info').classList.add('hidden');
    document.getElementById('enrolled-courses').innerHTML = '<p class="no-courses">No courses enrolled</p>';
    showNotification('Student logged out', 'info');
}

async function loadCourses() {
    try {
        const response = await fetch(`${API_BASE}/courses`);
        const courses = await response.json();
        displayCourses(courses);
    } catch (e) {
        showNotification('Failed to load courses', 'error');
    }
}

function displayCourses(courses) {
    const grid = document.getElementById('courses-grid');
    grid.innerHTML = courses.map(course => `
        <div class="course-card">
            <div class="course-header">
                <span class="course-code">${course.code}</span>
                <span class="course-credits">${course.credits} Credits</span>
            </div>
            <h3 class="course-title">${course.name}</h3>
            <p class="course-instructor">By ${course.instructor}</p>
            <p class="course-schedule">${course.schedule}</p>
            <p class="course-description">${course.description}</p>
            <div class="course-stats">
                <div class="stat-item">
                    <div class="stat-label">Spots</div>
                    <div class="stat-value">${course.available}/${course.capacity}</div>
                </div>
            </div>
            <button onclick="enrollCourse(${course.id})" class="btn btn-success" ${course.available === 0 ? 'disabled' : ''}>
                ${course.available === 0 ? 'Full' : 'Enroll Now'}
            </button>
        </div>
    `).join('');
}

async function enrollCourse(courseId) {
    if (!currentStudent) {
        showNotification('Please register first', 'error');
        return;
    }

    try {
        const response = await fetch(`${API_BASE}/enroll`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ student_id: currentStudent.id, course_id: courseId })
        });

        const result = await response.json();
        if (response.ok) {
            showNotification('Enrolled successfully!', 'success');
            loadCourses();
            loadEnrolledCourses();
        } else {
            showNotification(result.error || 'Enrollment failed', 'error');
        }
    } catch (e) {
        showNotification('Server unreachable', 'error');
    }
}

async function loadEnrolledCourses() {
    if (!currentStudent) return;
    try {
        const response = await fetch(`${API_BASE}/students/${currentStudent.id}/courses`);
        const courses = await response.json();
        const container = document.getElementById('enrolled-courses');
        
        if (courses.length === 0) {
            container.innerHTML = '<p class="no-courses">No courses enrolled yet</p>';
            return;
        }

        container.innerHTML = courses.map(course => `
            <div class="enrolled-course">
                <div class="enrolled-course-info">
                    <h4>${course.name} (${course.code})</h4>
                    <p>${course.instructor} • ${course.schedule}</p>
                </div>
                <button onclick="dropCourse(${course.id})" class="btn btn-danger">Drop</button>
            </div>
        `).join('');
    } catch (e) {}
}

async function dropCourse(courseId) {
    try {
        const response = await fetch(`${API_BASE}/drop`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ student_id: currentStudent.id, course_id: courseId })
        });
        if (response.ok) {
            showNotification('Course dropped', 'info');
            loadCourses();
            loadEnrolledCourses();
        }
    } catch (e) {}
}

function setupSearch() {
    document.getElementById('course-search').addEventListener('input', (e) => {
        const term = e.target.value.toLowerCase();
        document.querySelectorAll('.course-card').forEach(card => {
            const text = card.textContent.toLowerCase();
            card.style.display = text.includes(term) ? 'block' : 'none';
        });
    });
}

function showNotification(msg, type) {
    const el = document.getElementById('notification');
    el.textContent = msg;
    el.className = `notification show ${type}`;
    setTimeout(() => el.classList.remove('show'), 3000);
}

document.addEventListener('DOMContentLoaded', init);
