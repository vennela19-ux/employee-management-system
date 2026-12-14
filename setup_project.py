import os

FILES = {}

SETTINGS_EXTRA = r'''
# ---------- Custom settings ----------
import os
INSTALLED_APPS += ['rest_framework', 'rest_framework.authtoken', 'corsheaders', 'employees']
MIDDLEWARE.insert(0, 'corsheaders.middleware.CorsMiddleware')
CORS_ALLOWED_ORIGINS = ['http://localhost:5173', 'http://127.0.0.1:5173']
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': ['rest_framework.authentication.TokenAuthentication'],
    'DEFAULT_PERMISSION_CLASSES': ['rest_framework.permissions.IsAuthenticated'],
}
# Use MySQL when USE_MYSQL=1, otherwise SQLite (easy for first run)
if os.environ.get('USE_MYSQL') == '1':
    DATABASES = {'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': os.environ.get('DB_NAME', 'employee_db'),
        'USER': os.environ.get('DB_USER', 'root'),
        'PASSWORD': os.environ.get('DB_PASSWORD', ''),
        'HOST': os.environ.get('DB_HOST', '127.0.0.1'),
        'PORT': os.environ.get('DB_PORT', '3306'),
    }}
'''

FILES['backend/config/urls.py'] = r'''from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('employees.urls')),
]
'''

FILES['backend/employees/models.py'] = r'''from django.db import models


class Employee(models.Model):
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    email = models.EmailField(unique=True)
    department = models.CharField(max_length=80)
    designation = models.CharField(max_length=80)
    salary = models.DecimalField(max_digits=10, decimal_places=2)
    date_joined = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.first_name} {self.last_name}"
'''

FILES['backend/employees/serializers.py'] = r'''from django.contrib.auth.models import User
from rest_framework import serializers
from .models import Employee


class EmployeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Employee
        fields = '__all__'
        read_only_fields = ['created_at']


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model = User
        fields = ['username', 'email', 'password']

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)
'''

FILES['backend/employees/views.py'] = r'''from django.contrib.auth import authenticate
from rest_framework import viewsets, status
from rest_framework.authtoken.models import Token
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from .models import Employee
from .serializers import EmployeeSerializer, RegisterSerializer


class EmployeeViewSet(viewsets.ModelViewSet):
    """CRUD: list, create, retrieve, update, delete (login required)."""
    queryset = Employee.objects.all()
    serializer_class = EmployeeSerializer


@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    serializer = RegisterSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user = serializer.save()
    token, _ = Token.objects.get_or_create(user=user)
    return Response({'token': token.key, 'username': user.username}, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    user = authenticate(username=request.data.get('username'), password=request.data.get('password'))
    if not user:
        return Response({'detail': 'Invalid username or password'}, status=status.HTTP_400_BAD_REQUEST)
    token, _ = Token.objects.get_or_create(user=user)
    return Response({'token': token.key, 'username': user.username})
'''

FILES['backend/employees/urls.py'] = r'''from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import EmployeeViewSet, register, login

router = DefaultRouter()
router.register('employees', EmployeeViewSet)

urlpatterns = [
    path('register/', register),
    path('login/', login),
    path('', include(router.urls)),
]
'''

FILES['frontend/package.json'] = r'''{
  "name": "employee-frontend",
  "private": true,
  "version": "1.0.0",
  "type": "module",
  "scripts": { "dev": "vite", "build": "vite build" },
  "dependencies": {
    "axios": "^1.7.0",
    "react": "^18.3.1",
    "react-dom": "^18.3.1",
    "react-router-dom": "^6.26.0"
  },
  "devDependencies": {
    "@vitejs/plugin-react": "^4.3.0",
    "vite": "^5.4.0"
  }
}
'''

FILES['frontend/vite.config.js'] = r'''import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
export default defineConfig({ plugins: [react()] })
'''

FILES['frontend/index.html'] = r'''<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Employee Management System</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.jsx"></script>
  </body>
</html>
'''

FILES['frontend/src/main.jsx'] = r'''import React from 'react'
import ReactDOM from 'react-dom/client'
import { BrowserRouter } from 'react-router-dom'
import App from './App.jsx'
import './styles.css'

ReactDOM.createRoot(document.getElementById('root')).render(
  <BrowserRouter>
    <App />
  </BrowserRouter>
)
'''

FILES['frontend/src/api.js'] = r'''import axios from 'axios'

const api = axios.create({ baseURL: 'http://127.0.0.1:8000/api' })

// Attach the login token to every request
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) config.headers.Authorization = `Token ${token}`
  return config
})

export default api
'''

FILES['frontend/src/App.jsx'] = r'''import { Routes, Route, Navigate } from 'react-router-dom'
import Login from './pages/Login.jsx'
import Register from './pages/Register.jsx'
import Employees from './pages/Employees.jsx'

function PrivateRoute({ children }) {
  return localStorage.getItem('token') ? children : <Navigate to="/login" />
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />
      <Route path="/" element={<PrivateRoute><Employees /></PrivateRoute>} />
    </Routes>
  )
}
'''

FILES['frontend/src/pages/Login.jsx'] = r'''import { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import api from '../api'

export default function Login() {
  const [form, setForm] = useState({ username: '', password: '' })
  const [error, setError] = useState('')
  const navigate = useNavigate()

  const handleChange = (e) => setForm({ ...form, [e.target.name]: e.target.value })

  const handleSubmit = async (e) => {
    e.preventDefault()
    try {
      const { data } = await api.post('/login/', form)
      localStorage.setItem('token', data.token)
      localStorage.setItem('username', data.username)
      navigate('/')
    } catch (err) {
      setError(err.response?.data?.detail || 'Login failed')
    }
  }

  return (
    <div className="card auth">
      <h2>Login</h2>
      {error && <p className="error">{error}</p>}
      <form onSubmit={handleSubmit}>
        <input name="username" placeholder="Username" value={form.username} onChange={handleChange} required />
        <input name="password" type="password" placeholder="Password" value={form.password} onChange={handleChange} required />
        <button type="submit">Login</button>
      </form>
      <p>New user? <Link to="/register">Register</Link></p>
    </div>
  )
}
'''

FILES['frontend/src/pages/Register.jsx'] = r'''import { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import api from '../api'

export default function Register() {
  const [form, setForm] = useState({ username: '', email: '', password: '' })
  const [error, setError] = useState('')
  const navigate = useNavigate()

  const handleChange = (e) => setForm({ ...form, [e.target.name]: e.target.value })

  const handleSubmit = async (e) => {
    e.preventDefault()
    try {
      const { data } = await api.post('/register/', form)
      localStorage.setItem('token', data.token)
      localStorage.setItem('username', data.username)
      navigate('/')
    } catch (err) {
      setError(JSON.stringify(err.response?.data || 'Registration failed'))
    }
  }

  return (
    <div className="card auth">
      <h2>Register</h2>
      {error && <p className="error">{error}</p>}
      <form onSubmit={handleSubmit}>
        <input name="username" placeholder="Username" value={form.username} onChange={handleChange} required />
        <input name="email" type="email" placeholder="Email" value={form.email} onChange={handleChange} required />
        <input name="password" type="password" placeholder="Password (min 6 chars)" value={form.password} onChange={handleChange} required minLength={6} />
        <button type="submit">Create account</button>
      </form>
      <p>Already registered? <Link to="/login">Login</Link></p>
    </div>
  )
}
'''

FILES['frontend/src/pages/Employees.jsx'] = r'''import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import api from '../api'

const emptyForm = {
  first_name: '', last_name: '', email: '', department: '',
  designation: '', salary: '', date_joined: '',
}

export default function Employees() {
  const [employees, setEmployees] = useState([])
  const [form, setForm] = useState(emptyForm)
  const [editingId, setEditingId] = useState(null)
  const [error, setError] = useState('')
  const navigate = useNavigate()

  const load = async () => {
    try {
      const { data } = await api.get('/employees/')
      setEmployees(data)
    } catch (err) {
      if (err.response?.status === 401) logout()
    }
  }

  useEffect(() => { load() }, [])

  const logout = () => {
    localStorage.clear()
    navigate('/login')
  }

  const handleChange = (e) => setForm({ ...form, [e.target.name]: e.target.value })

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    try {
      if (editingId) await api.put(`/employees/${editingId}/`, form)   // EDIT
      else await api.post('/employees/', form)                         // ADD
      setForm(emptyForm)
      setEditingId(null)
      load()
    } catch (err) {
      setError(JSON.stringify(err.response?.data || 'Something went wrong'))
    }
  }

  const handleEdit = (emp) => {
    setEditingId(emp.id)
    setForm({
      first_name: emp.first_name, last_name: emp.last_name, email: emp.email,
      department: emp.department, designation: emp.designation,
      salary: emp.salary, date_joined: emp.date_joined,
    })
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }

  const handleDelete = async (id) => {                                  // DELETE
    if (!window.confirm('Delete this employee?')) return
    await api.delete(`/employees/${id}/`)
    load()
  }

  return (
    <div className="container">
      <header>
        <h1>Employee Management System</h1>
        <div>
          <span>Hi, {localStorage.getItem('username')}</span>
          <button className="secondary" onClick={logout}>Logout</button>
        </div>
      </header>

      <form className="card grid" onSubmit={handleSubmit}>
        <h3>{editingId ? 'Edit Employee' : 'Add Employee'}</h3>
        {error && <p className="error">{error}</p>}
        <input name="first_name" placeholder="First name" value={form.first_name} onChange={handleChange} required />
        <input name="last_name" placeholder="Last name" value={form.last_name} onChange={handleChange} required />
        <input name="email" type="email" placeholder="Email" value={form.email} onChange={handleChange} required />
        <input name="department" placeholder="Department" value={form.department} onChange={handleChange} required />
        <input name="designation" placeholder="Designation" value={form.designation} onChange={handleChange} required />
        <input name="salary" type="number" step="0.01" placeholder="Salary" value={form.salary} onChange={handleChange} required />
        <input name="date_joined" type="date" value={form.date_joined} onChange={handleChange} required />
        <div>
          <button type="submit">{editingId ? 'Update' : 'Add'}</button>
          {editingId && (
            <button type="button" className="secondary" onClick={() => { setEditingId(null); setForm(emptyForm) }}>
              Cancel
            </button>
          )}
        </div>
      </form>

      <table>
        <thead>
          <tr><th>Name</th><th>Email</th><th>Department</th><th>Designation</th><th>Salary</th><th>Joined</th><th>Actions</th></tr>
        </thead>
        <tbody>
          {employees.length === 0 && <tr><td colSpan="7">No employees yet.</td></tr>}
          {employees.map((emp) => (
            <tr key={emp.id}>
              <td>{emp.first_name} {emp.last_name}</td>
              <td>{emp.email}</td>
              <td>{emp.department}</td>
              <td>{emp.designation}</td>
              <td>{emp.salary}</td>
              <td>{emp.date_joined}</td>
              <td>
                <button onClick={() => handleEdit(emp)}>Edit</button>
                <button className="danger" onClick={() => handleDelete(emp.id)}>Delete</button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
'''

FILES['frontend/src/styles.css'] = r'''* { box-sizing: border-box; }
body { font-family: Arial, sans-serif; background: #f4f6fb; margin: 0; color: #222; }
.container { max-width: 1100px; margin: 0 auto; padding: 20px; }
header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
header span { margin-right: 10px; }
.card { background: #fff; padding: 20px; border-radius: 10px; box-shadow: 0 2px 8px rgba(0,0,0,.08); margin-bottom: 20px; }
.auth { max-width: 380px; margin: 80px auto; }
.auth form { display: flex; flex-direction: column; gap: 10px; }
.grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; }
.grid h3, .grid .error { grid-column: 1 / -1; margin: 0; }
input { padding: 10px; border: 1px solid #ccc; border-radius: 6px; font-size: 14px; }
button { background: #4f46e5; color: #fff; border: 0; padding: 9px 16px; border-radius: 6px; cursor: pointer; margin-right: 6px; }
button.secondary { background: #6b7280; }
button.danger { background: #dc2626; }
table { width: 100%; border-collapse: collapse; background: #fff; border-radius: 10px; overflow: hidden; }
th, td { padding: 10px; text-align: left; border-bottom: 1px solid #eee; font-size: 14px; }
th { background: #eef0ff; }
.error { color: #dc2626; font-size: 14px; }
@media (max-width: 800px) { .grid { grid-template-columns: 1fr; } }
'''

for path, content in FILES.items():
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print("created", path)

with open("backend/config/settings.py", "a", encoding="utf-8") as f:
    f.write("\n" + SETTINGS_EXTRA)
print("updated backend/config/settings.py")
print("Done!")