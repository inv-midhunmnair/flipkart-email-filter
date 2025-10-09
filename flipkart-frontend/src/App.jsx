// src/App.jsx
import React from "react";
import { Routes, Route } from "react-router-dom";
import UserListPage from "./pages/UserListPage";
import OrdersPage from "./pages/OrdersPage";

function App() {
  return (
    <Routes>
      <Route path="/" element={<UserListPage />} />
      <Route path="/orders/:userId" element={<OrdersPage />} />
    </Routes>
  );
}

export default App;
