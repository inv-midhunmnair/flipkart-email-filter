import React, { useEffect, useState } from "react";
import { useNavigate, useLocation } from "react-router-dom";
import api from "../api";
import {
  Box,
  Typography,
  Card,
  CardContent,
  TextField,
  Button,
  Stack,
  Snackbar,
  Alert,
} from "@mui/material";

function UserListPage() {
  const [users, setUsers] = useState([]);
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [snackbarOpen, setSnackbarOpen] = useState(false);
  const [snackbarMessage, setSnackbarMessage] = useState("");
  const navigate = useNavigate();
  const location = useLocation();

  // Fetch users and check error on mount
  useEffect(() => {
    fetchUsers();

    // Parse query params manually
    const params = new URLSearchParams(window.location.search);
    const error = params.get("error");
    if (error === "wrong_email") {
      setSnackbarMessage(
        "You logged in with a different email than the selected user!"
      );
      setSnackbarOpen(true);

      // Remove the query param from URL after showing the snackbar
      window.history.replaceState({}, document.title, "/user-list");
    }
  }, []);

  const fetchUsers = async () => {
    try {
      const res = await api.get("add-user/");
      setUsers(res.data);
    } catch (error) {
      console.error(error);
    }
  };

  const handleAddUser = async () => {
    if (!name || !email) return setSnackbarMessage("Enter name and email");

    try {
      await api.post("add-user/", { name, email });
      setName("");
      setEmail("");
      fetchUsers();
    } catch (error) {
      console.error(error);
    }
  };

  const handleAuthenticate = (userId) => {
    window.location.href = `http://127.0.0.1:8000/api/users/${userId}/auth/google/`;
  };

  const handleViewOrders = (user) => {
    localStorage.setItem("authenticatedUserId", user.id);
    navigate(`/orders/${user.id}`, { state: { name: user.name } });
  };

  const handleCloseSnackbar = () => {
    setSnackbarOpen(false);
  };

  return (
    <Box sx={{ p: 4 }}>
      <Typography variant="h4" gutterBottom>
        User Management
      </Typography>

      {/* Add User Form */}
      <Card sx={{ mb: 4, p: 2, boxShadow: 3 }}>
        <Stack
          spacing={2}
          direction={{ xs: "column", sm: "row" }}
          alignItems="center"
        >
          <TextField
            label="Name"
            value={name}
            onChange={(e) => setName(e.target.value)}
            fullWidth
          />
          <TextField
            label="Email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            fullWidth
          />
          <Button variant="contained" color="primary" onClick={handleAddUser}>
            Add User
          </Button>
        </Stack>
      </Card>

      {/* User List */}
      <Typography variant="h5" gutterBottom>
        Users
      </Typography>
      <Stack spacing={2}>
        {users.map((user) => (
          <Card key={user.id} sx={{ p: 2, boxShadow: 2 }}>
            <CardContent
              sx={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
              }}
            >
              <Box>
                <Typography variant="h6">{user.name}</Typography>
                <Typography variant="body2">{user.email}</Typography>
              </Box>
              <Box>
                {!user.is_google_authenticated ? (
                  <Button
                    variant="outlined"
                    color="secondary"
                    onClick={() => handleAuthenticate(user.id)}
                  >
                    Authenticate
                  </Button>
                ) : (
                  <Button
                    variant="contained"
                    color="success"
                    onClick={() => handleViewOrders(user)}
                  >
                    View Orders
                  </Button>
                )}
              </Box>
            </CardContent>
          </Card>
        ))}
      </Stack>

      {/* Snackbar */}
      <Snackbar
        open={snackbarOpen}
        autoHideDuration={6000}
        onClose={handleCloseSnackbar}
        anchorOrigin={{ vertical: "top", horizontal: "center" }}
      >
        <Alert
          onClose={handleCloseSnackbar}
          severity="error"
          sx={{ width: "100%" }}
        >
          {snackbarMessage}
        </Alert>
      </Snackbar>
    </Box>
  );
}

export default UserListPage;
