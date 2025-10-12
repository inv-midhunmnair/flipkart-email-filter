import React, { useEffect, useState, useCallback } from "react";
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
  Divider,
} from "@mui/material";
import GoogleIcon from "@mui/icons-material/Google";

const inputSx = {
  "& .MuiOutlinedInput-root": { borderRadius: 2, minHeight: 40 },
  "& .MuiInputBase-input": { py: 1 },
};

const UserCard = ({ user, onAuthenticate, onViewOrders }) => (
  <Card
    sx={{
      p: 2,
      borderRadius: 2,
      boxShadow: 2,
      transition: "0.3s",
      "&:hover": { boxShadow: 6, transform: "translateY(-2px)" },
    }}
  >
    <CardContent
      sx={{
        display: "flex",
        justifyContent: "space-between",
        alignItems: "center",
        flexWrap: "wrap",
        gap: 2,
      }}
    >
      <Box>
        <Typography variant="subtitle1" fontWeight={600}>
          {user.name}
        </Typography>
        <Typography variant="body2" color="text.secondary">
          {user.email}
        </Typography>
      </Box>
      <Stack direction="row" spacing={1}>
        {!user.is_google_authenticated ? (
          <Button
            variant="contained"
            size="small"
            startIcon={<GoogleIcon />}
            onClick={() => onAuthenticate(user.id)}
            sx={{
              textTransform: "none",
              backgroundColor: "#4285F4",
              color: "#fff",
              "&:hover": { backgroundColor: "#357ae8" },
              borderRadius: 2,
              minWidth: 140,
              py: 0.7,
              fontSize: 13,
            }}
          >
            Authenticate
          </Button>
        ) : (
          <Button
            variant="contained"
            color="success"
            size="small"
            onClick={() => onViewOrders(user)}
            sx={{
              textTransform: "none",
              borderRadius: 2,
              minWidth: 100,
              py: 0.7,
              fontSize: 13,
            }}
          >
            View Orders
          </Button>
        )}
      </Stack>
    </CardContent>
  </Card>
);

const UserListPage = () => {
  const [users, setUsers] = useState([]);
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [errors, setErrors] = useState({ name: "", email: "" });
  const [snackbar, setSnackbar] = useState({ open: false, message: "", severity: "error" });

  const navigate = useNavigate();

  const fetchUsers = useCallback(async () => {
    try {
      const res = await api.get("add-user/");
      setUsers(res.data);
    } catch (err) {
      console.error(err);
    }
  }, []);

  useEffect(() => {
    fetchUsers();

    const params = new URLSearchParams(window.location.search);
    if (params.get("error") === "wrong_email") {
      setSnackbar({
        open: true,
        message: "You are not allowed to authenticate with this email!",
        severity: "error",
      });
      window.history.replaceState({}, document.title, "/");
    }
  }, [fetchUsers]);

  const validateFrontend = () => {
    const newErrors = { name: "", email: "" };
    let valid = true;

    const trimmedName = name.trim();
    const trimmedEmail = email.trim();

    if (!trimmedName) {
      newErrors.name = "Name is required.";
      valid = false;
    } else if (trimmedName.length < 3) {
      newErrors.name = "Name must be at least 3 characters.";
      valid = false;
    } else if (!/^[A-Za-z\s]+$/.test(trimmedName)) {
      newErrors.name = "Only letters and spaces are allowed.";
      valid = false;
    }

    if (!trimmedEmail) {
      newErrors.email = "Email is required.";
      valid = false;
    } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(trimmedEmail)) {
      newErrors.email = "Enter a valid email address.";
      valid = false;
    }

    setErrors(newErrors);
    return valid;
  };

  const handleAddUser = async () => {
    if (!validateFrontend()) return;

    try {
      await api.post("add-user/", { name, email });
      setName("");
      setEmail("");
      setErrors({});
      fetchUsers();
      setSnackbar({ open: true, message: "User added successfully!", severity: "success" });
    } catch (err) {
      const backendData = err.response?.data || {};
      const backendErrors = { name: "", email: "" };

      if (backendData.name) backendErrors.name = backendData.name[0];
      if (backendData.email) backendErrors.email = backendData.email[0];
      if (backendData.error) {
        const errorLower = backendData.error.toLowerCase();
        if (errorLower.includes("email")) backendErrors.email = backendData.error;
        else if (errorLower.includes("name")) backendErrors.name = backendData.error;
        else
          setSnackbar({ open: true, message: backendData.error, severity: "error" });
      }
      setErrors(backendErrors);
    }
  };

  const handleAuthenticate = (userId) =>
    (window.location.href = `http://127.0.0.1:8000/api/users/${userId}/auth/google/`);

  const handleViewOrders = (user) => {
    localStorage.setItem("authenticatedUserId", user.id);
    navigate(`/orders/${user.id}`, { state: { name: user.name } });
  };

  return (
    <Box sx={{ p: { xs: 2, md: 4 }, maxWidth: 950, mx: "auto" }}>
      <Typography
        variant="h4"
        mb={3}
        fontWeight={700}
        textAlign="center"
        color="primary"
      >
        Flipkart Order Details Viewer
      </Typography>

      {/* Add User Form */}
      <Card sx={{ mb: 5, p: { xs: 3, sm: 4 }, borderRadius: 3, boxShadow: 3 }}>
        <Stack direction={{ xs: "column", sm: "row" }} spacing={2} alignItems="flex-start">
          <TextField
            label="Full Name"
            value={name}
            onChange={(e) => setName(e.target.value)}
            fullWidth
            size="small"
            error={!!errors.name}
            helperText={errors.name || " "}
            FormHelperTextProps={{ sx: { minHeight: "1.2em" } }}
            sx={inputSx}
          />
          <TextField
            label="Email Address"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            fullWidth
            size="small"
            error={!!errors.email}
            helperText={errors.email || " "}
            FormHelperTextProps={{ sx: { minHeight: "1.2em" } }}
            sx={inputSx}
          />
          <Box sx={{ display: "flex", alignItems: "center" }}>
            <Button
              variant="contained"
              onClick={handleAddUser}
              sx={{
                minWidth: 90,
                height: 40,
                fontWeight: 500,
                borderRadius: 2,
                textTransform: "none",
              }}
            >
              Add
            </Button>
          </Box>
        </Stack>
      </Card>

      {/* Existing Users */}
      <Typography variant="h6" mb={2} fontWeight={600} color="text.primary">
        Users List
      </Typography>
      <Divider sx={{ mb: 3 }} />

      {users.length === 0 ? (
        <Typography color="text.secondary" align="center" py={4}>
          No users added yet.
        </Typography>
      ) : (
        <Stack spacing={2}>
          {users.map((user) => (
            <UserCard
              key={user.id}
              user={user}
              onAuthenticate={handleAuthenticate}
              onViewOrders={handleViewOrders}
            />
          ))}
        </Stack>
      )}

      <Snackbar
        open={snackbar.open}
        autoHideDuration={4000}
        onClose={() => setSnackbar({ ...snackbar, open: false })}
        anchorOrigin={{ vertical: "top", horizontal: "center" }}
      >
        <Alert
          severity={snackbar.severity}
          onClose={() => setSnackbar({ ...snackbar, open: false })}
          sx={{ width: "100%" }}
        >
          {snackbar.message}
        </Alert>
      </Snackbar>
    </Box>
  );
};

export default UserListPage;
