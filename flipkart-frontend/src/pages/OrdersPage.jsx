// src/pages/OrdersPage.jsx
import React, { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import api from "../api";
import {
  Box,
  Typography,
  Card,
  CardContent,
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableRow,
  Divider,
  Button,
  Stack,
} from "@mui/material";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";

function OrdersPage() {
  const { userId } = useParams();
  const navigate = useNavigate();
  const [orders, setOrders] = useState([]);

  useEffect(() => {
    fetchOrders();
  }, [userId]);

  const fetchOrders = async () => {
    try {
      const res = await api.get(`orders/?user_id=${userId}`);
      setOrders(res.data.orders);
    } catch (error) {
      console.error(error);
    }
  };

  const handleBack = () => {
    navigate("/"); // Back to user list
  };

  return (
    <Box
      sx={{
        minHeight: "100vh",
        background: "linear-gradient(120deg, #f1f8e9, #c8e6c9)",
        py: 6,
      }}
    >
      <Box sx={{ maxWidth: 900, mx: "auto", px: { xs: 2, md: 4 } }}>
        {/* Back Button */}
        <Button
          variant="outlined"
          startIcon={<ArrowBackIcon />}
          onClick={handleBack}
          sx={{ mb: 4 }}
        >
          Back to Users
        </Button>

        <Typography
          variant="h4"
          gutterBottom
          sx={{ fontWeight: 600, mb: 4, color: "#2e7d32" }}
        >
          Order History
        </Typography>

        {orders.length === 0 ? (
          <Typography sx={{ fontSize: 16, color: "#555" }}>
            No orders found yet.
          </Typography>
        ) : (
          orders.map((order) => (
            <Card
              key={order.order_id}
              sx={{
                mb: 4,
                boxShadow: 4,
                borderRadius: 3,
                transition: "all 0.3s ease",
                "&:hover": { boxShadow: 7, transform: "scale(1.02)" },
              }}
            >
              <CardContent>
                <Box
                  sx={{
                    display: "flex",
                    justifyContent: "space-between",
                    flexWrap: "wrap",
                    mb: 1,
                  }}
                >
                  <Typography variant="h6" fontWeight={500}>
                    Order ID: {order.order_id || "-"}
                  </Typography>
                  <Typography
                    variant="subtitle1"
                    sx={{
                      color:
                        order.status === "Confirmed" ? "#2e7d32" : "#d32f2f",
                      fontWeight: 500,
                    }}
                  >
                    {order.status || "Pending"}
                  </Typography>
                </Box>

                <Divider sx={{ mb: 2 }} />

                {/* Products Table */}
                <Table size="small">
                  <TableHead>
                    <TableRow>
                      <TableCell sx={{ fontWeight: 600 }}>Product</TableCell>
                      <TableCell sx={{ fontWeight: 600 }}>Price</TableCell>
                      <TableCell sx={{ fontWeight: 600 }}>Qty</TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {order.products.map((product, idx) => (
                      <TableRow key={idx}>
                        <TableCell>{product.product_name}</TableCell>
                        <TableCell>₹{product.price}</TableCell>
                        <TableCell>{product.quantity}</TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>

                {/* Order Details */}
                <Stack
                  direction={{ xs: "column", sm: "row" }}
                  spacing={{ xs: 1, sm: 4 }}
                  mt={2}
                >
                  <Typography variant="body2">
                    <strong>Total:</strong> ₹{order.total_amount || 0}
                  </Typography>
                  <Typography variant="body2">
                    <strong>Seller:</strong> {order.seller || "-"}
                  </Typography>
                  <Typography variant="body2">
                    <strong>Order Date:</strong>{" "}
                    {order.ordered_date
                      ? new Date(order.ordered_date).toLocaleDateString()
                      : "-"}
                  </Typography>
                  <Typography variant="body2">
                    <strong>Expected Delivery:</strong>{" "}
                    {order.expected_delivery_date
                      ? new Date(
                          order.expected_delivery_date
                        ).toLocaleDateString()
                      : "N/A"}
                  </Typography>
                </Stack>
              </CardContent>
            </Card>
          ))
        )}
      </Box>
    </Box>
  );
}

export default OrdersPage;
