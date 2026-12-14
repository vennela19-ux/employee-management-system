import { useEffect, useState } from 'react'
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
