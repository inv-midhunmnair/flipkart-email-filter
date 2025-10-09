import React from "react";
import { Navigate } from "react-router-dom";

function ProtectedRoute({ children, userId }) {
  const authenticatedUserId = localStorage.getItem("authenticatedUserId");

  if (!authenticatedUserId || authenticatedUserId !== userId) {
    return <Navigate to="/" replace />;
  }

  return children;
}

export default ProtectedRoute;
