// src/pages/OrdersPage.jsx
import React, { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom"; // ✅ Added useNavigate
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
  Button, // ✅ Added Button
} from "@mui/material";
import ArrowBackIcon from "@mui/icons-material/ArrowBack"; // ✅ Optional icon

function OrdersPage() {
  const { userId } = useParams();
  const navigate = useNavigate(); // ✅ For navigation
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

  // ✅ Handle back navigation
  const handleBack = () => {
    navigate("/"); // takes back to the user listing page
  };

  return (
    <Box sx={{ p: 4 }}>
      {/* ✅ Back button at top */}
      <Button
        variant="outlined"
        startIcon={<ArrowBackIcon />}
        onClick={handleBack}
        sx={{ mb: 3 }}
      >
        Back to Users
      </Button>

      <Typography variant="h4" gutterBottom>
        Here is your Order History
      </Typography>

      {orders.length === 0 ? (
        <Typography>You don't have any orders for now</Typography>
      ) : (
        orders.map((order) => (
          <Card key={order.order_id} sx={{ mb: 3, boxShadow: 3 }}>
            <CardContent>
              <Box
                sx={{
                  display: "flex",
                  justifyContent: "space-between",
                  mb: 1,
                }}
              >
                <Typography variant="h6">Order ID: {order.order_id}</Typography>
                <Typography
                  variant="subtitle1"
                  color={order.status === "Confirmed" ? "green" : "red"}
                >
                  {order.status}
                </Typography>
              </Box>

              <Divider sx={{ mb: 2 }} />

              <Table>
                <TableHead>
                  <TableRow>
                    <TableCell>Product Name</TableCell>
                    <TableCell>Price</TableCell>
                    <TableCell>Quantity</TableCell>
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

              <Box sx={{ mt: 2 }}>
                <Typography>
                  <strong>Total Amount:</strong> ₹{order.total_amount}
                </Typography>
                <Typography>
                  <strong>Seller:</strong> {order.seller}
                </Typography>
                <Typography>
                  <strong>Order Date:</strong>{" "}
                  {order.ordered_date
                    ? new Date(order.ordered_date).toLocaleDateString()
                    : "-"}
                </Typography>
                <Typography>
                  <strong>Expected Delivery:</strong>{" "}
                  {order.expected_delivery_date
                    ? new Date(
                        order.expected_delivery_date
                      ).toLocaleDateString()
                    : "Not Available"}
                </Typography>
              </Box>
            </CardContent>
          </Card>
        ))
      )}
    </Box>
  );
}

export default OrdersPage;
