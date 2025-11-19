import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './contexts/AuthContext';
import Login from './components/Login';
import Register from './components/Register';
import Dashboard from './components/Dashboard';
import Policies from './components/Policies';
import Claims from './components/Claims';
import PolicyForm from './components/PolicyForm';
import ClaimForm from './components/ClaimForm';
import Navbar from './components/Navbar';
import './App.css';

const PrivateRoute = ({ children }) => {
  const { isAuthenticated } = useAuth();
  return isAuthenticated ? children : <Navigate to="/login" />;
};

function App() {
  return (
    <AuthProvider>
      <Router>
        <div className="App">
          <Navbar />
          <div className="container">
            <Routes>
              <Route path="/login" element={<Login />} />
              <Route path="/register" element={<Register />} />
              <Route
                path="/dashboard"
                element={
                  <PrivateRoute>
                    <Dashboard />
                  </PrivateRoute>
                }
              />
              <Route
                path="/policies"
                element={
                  <PrivateRoute>
                    <Policies />
                  </PrivateRoute>
                }
              />
              <Route
                path="/policies/new"
                element={
                  <PrivateRoute>
                    <PolicyForm />
                  </PrivateRoute>
                }
              />
              <Route
                path="/policies/edit/:id"
                element={
                  <PrivateRoute>
                    <PolicyForm />
                  </PrivateRoute>
                }
              />
              <Route
                path="/claims"
                element={
                  <PrivateRoute>
                    <Claims />
                  </PrivateRoute>
                }
              />
              <Route
                path="/claims/new"
                element={
                  <PrivateRoute>
                    <ClaimForm />
                  </PrivateRoute>
                }
              />
              <Route
                path="/claims/edit/:id"
                element={
                  <PrivateRoute>
                    <ClaimForm />
                  </PrivateRoute>
                }
              />
              <Route path="/" element={<Navigate to="/dashboard" />} />
            </Routes>
          </div>
        </div>
      </Router>
    </AuthProvider>
  );
}

export default App;

