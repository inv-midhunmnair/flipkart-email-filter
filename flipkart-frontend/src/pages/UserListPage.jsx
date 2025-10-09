import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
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

const UserListPage = () => {
  const [users, setUsers] = useState([]);
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [snackbar, setSnackbar] = useState({ open: false, message: "" });
  const navigate = useNavigate();

  useEffect(() => {
    fetchUsers();

    const params = new URLSearchParams(window.location.search);
    if (params.get("error") === "wrong_email") {
      setSnackbar({
        open: true,
        message: "You logged in with a different email!",
      });
      window.history.replaceState({}, document.title, "/user-list");
    }
  }, []);

  const fetchUsers = async () => {
    try {
      const res = await api.get("add-user/");
      setUsers(res.data);
    } catch (err) {
      console.error(err);
    }
  };

  const handleAddUser = async () => {
    if (!name.trim() || !email.trim()) {
      return setSnackbar({
        open: true,
        message: "Name and Email are required!",
      });
    }

    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!emailRegex.test(email)) {
      return setSnackbar({
        open: true,
        message: "Enter a valid email address!",
      });
    }

    try {
      await api.post("add-user/", { name, email });
      setName("");
      setEmail("");
      fetchUsers();
    } catch (err) {
      const backendErrors = err.response?.data
        ? Object.values(err.response.data).flat().join(" ")
        : "Something went wrong!";
      setSnackbar({ open: true, message: backendErrors });
    }
  };

  const handleAuthenticate = (userId) =>
    (window.location.href = `http://127.0.0.1:8000/api/users/${userId}/auth/google/`);

  const handleViewOrders = (user) => {
    localStorage.setItem("authenticatedUserId", user.id);
    navigate(`/orders/${user.id}`, { state: { name: user.name } });
  };

  return (
    <Box sx={{ p: { xs: 2, md: 4 }, maxWidth: 900, mx: "auto" }}>
      <Typography variant="h4" mb={3} color="primary" align="center">
        User Management
      </Typography>

      {/* Add User Form */}
      <Card sx={{ mb: 4, p: 3, boxShadow: 4, borderRadius: 2 }}>
        <Typography variant="h6" mb={2}>
          Add New User
        </Typography>
        <Stack
          direction={{ xs: "column", sm: "row" }}
          spacing={2}
          alignItems="center"
        >
          <TextField
            label="Name"
            value={name}
            onChange={(e) => setName(e.target.value)}
            fullWidth
            size="small"
          />
          <TextField
            label="Email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            fullWidth
            size="small"
          />
          <Button
            variant="contained"
            color="primary"
            onClick={handleAddUser}
            sx={{ whiteSpace: "nowrap", px: 4 }}
          >
            Add User
          </Button>
        </Stack>
      </Card>

      {/* User List */}
      <Typography variant="h5" mb={2}>
        Users
      </Typography>
      <Stack spacing={2}>
        {users.map((user) => (
          <Card
            key={user.id}
            sx={{
              p: 2,
              boxShadow: 3,
              borderRadius: 2,
              "&:hover": { boxShadow: 6 },
            }}
          >
            <CardContent
              sx={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
                flexWrap: "wrap",
              }}
            >
              <Box sx={{ minWidth: 200 }}>
                <Typography variant="subtitle1" fontWeight={500}>
                  {user.name}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  {user.email}
                </Typography>
              </Box>
              <Stack
                direction={{ xs: "column", sm: "row" }}
                spacing={1}
                sx={{ mt: { xs: 1, sm: 0 } }}
              >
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
              </Stack>
            </CardContent>
          </Card>
        ))}
      </Stack>

      {/* Snackbar */}
      <Snackbar
        open={snackbar.open}
        autoHideDuration={5000}
        onClose={() => setSnackbar({ ...snackbar, open: false })}
        anchorOrigin={{ vertical: "top", horizontal: "center" }}
      >
        <Alert
          onClose={() => setSnackbar({ ...snackbar, open: false })}
          severity="error"
          sx={{ width: "100%" }}
        >
          {snackbar.message}
        </Alert>
      </Snackbar>
    </Box>
  );
};

export default UserListPage;
