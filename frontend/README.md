# Frontend - React Application

This is the React frontend for the Insurance Application.

## Features

- User authentication (login/register)
- Role-based access control (Admin & User)
- Insurance policy management (CRUD)
- Claims management (CRUD)
- Modern, responsive UI
- Dashboard with statistics

## Setup

1. Install dependencies:
```bash
npm install
```

2. Start development server:
```bash
npm start
```

The app will open at http://localhost:3000

## Environment Variables

Create a `.env` file in the frontend directory:
```
REACT_APP_API_URL=http://localhost:5000
```

## Available Scripts

- `npm start` - Start development server
- `npm build` - Build for production
- `npm test` - Run tests

## Project Structure

```
src/
├── components/       # React components
│   ├── Login.js
│   ├── Register.js
│   ├── Dashboard.js
│   ├── Policies.js
│   ├── PolicyForm.js
│   ├── Claims.js
│   ├── ClaimForm.js
│   └── Navbar.js
├── contexts/         # React contexts
│   └── AuthContext.js
├── services/         # API services
│   └── api.js
├── App.js           # Main app component
└── index.js         # Entry point
```

