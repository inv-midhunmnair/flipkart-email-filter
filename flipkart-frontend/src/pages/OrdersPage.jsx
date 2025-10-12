import React, { useEffect, useState, useCallback } from "react";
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
  Chip,
} from "@mui/material";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";

// Helper to format date
const formatDate = (date) =>
  date ? new Date(date).toLocaleDateString() : "Not Available";

// Status color mapping
const STATUS_COLORS = {
  confirmed: "success",
  shipped: "warning",
  delivered: "primary",
  cancelled: "error",
};

const OrdersPage = () => {
  const { userId } = useParams();
  const navigate = useNavigate();
  const [orders, setOrders] = useState([]);

  const fetchOrders = useCallback(async () => {
    try {
      const res = await api.get(`orders/?user_id=${userId}`);
      setOrders(res.data.orders);
    } catch (err) {
      console.error(err);
    }
  }, [userId]);

  useEffect(() => {
    fetchOrders();
  }, [fetchOrders]);

  const handleBack = () => navigate("/"); // Back to user list

  const getStatusColor = (status) =>
    STATUS_COLORS[status?.toLowerCase()] || "default";

  const getOverallStatus = (products) => {
    const statuses = products.map((p) => p.status?.toLowerCase());
    if (statuses.includes("delivered")) return "Delivered";
    if (statuses.includes("confirmed")) return "Confirmed";
    if (statuses.every((s) => s === "cancelled")) return "Cancelled";
    return "Pending";
  };

  // Product table row component
  const ProductRow = ({ product }) => (
    <TableRow sx={{ "&:hover": { backgroundColor: "#f9f9f9" } }}>
      <TableCell>{product.product_name}</TableCell>
      <TableCell>{product.seller}</TableCell>
      <TableCell>₹{product.price}</TableCell>
      <TableCell>{product.quantity}</TableCell>
      <TableCell>
        <Chip
          label={product.status?.toUpperCase()}
          color={getStatusColor(product.status)}
          size="small"
          variant="outlined"
        />
      </TableCell>
      <TableCell>{formatDate(product.expected_delivery_date)}</TableCell>
      <TableCell>{formatDate(product.actual_delivery_date)}</TableCell>
    </TableRow>
  );

  return (
    <Box sx={{ minHeight: "100vh", backgroundColor: "#fff", py: 6 }}>
      <Box sx={{ maxWidth: 900, mx: "auto", px: { xs: 2, md: 4 } }}>
        <Button
          variant="outlined"
          startIcon={<ArrowBackIcon />}
          onClick={handleBack}
          sx={{
            mb: 4,
            borderColor: "#1976d2",
            color: "#1976d2",
            "&:hover": { backgroundColor: "#e3f2fd", borderColor: "#115293" },
          }}
        >
          Back to Users
        </Button>

        <Typography
          variant="h4"
          gutterBottom
          sx={{ fontWeight: 600, mb: 4, color: "#1976d2" }}
        >
          Order History
        </Typography>

        {orders.length === 0 ? (
          <Typography sx={{ fontSize: 16, color: "#555" }}>
            No orders found yet.
          </Typography>
        ) : (
          orders.map((order) => {
            const overallStatus = getOverallStatus(order.products);
            return (
              <Card
                key={order.id}
                sx={{
                  mb: 4,
                  boxShadow: 2,
                  borderRadius: 2,
                  transition: "all 0.3s ease",
                  backgroundColor: "#fff",
                  "&:hover": { boxShadow: 4, transform: "scale(1.02)" },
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
                    <Typography variant="h6" fontWeight={500} color="#1565c0">
                      Order ID: {order.order_id}
                    </Typography>
                    <Chip
                      label={overallStatus.toUpperCase()}
                      color={getStatusColor(overallStatus)}
                      variant="filled"
                      sx={{ fontWeight: 600 }}
                    />
                  </Box>

                  <Divider sx={{ mb: 2, borderColor: "#e0e0e0" }} />

                  <Table size="small">
                    <TableHead>
                      <TableRow sx={{ backgroundColor: "#fff" }}>
                        {[
                          "Product",
                          "Seller",
                          "Price",
                          "Qty",
                          "Status",
                          "Expected Delivery",
                          "Actual Delivery",
                        ].map((head) => (
                          <TableCell key={head} sx={{ fontWeight: 600 }}>
                            {head}
                          </TableCell>
                        ))}
                      </TableRow>
                    </TableHead>
                    <TableBody>
                      {order.products.map((p) => (
                        <ProductRow key={p.id} product={p} />
                      ))}
                    </TableBody>
                  </Table>

                  <Stack
                    direction={{ xs: "column", sm: "row" }}
                    spacing={{ xs: 1, sm: 4 }}
                    mt={2}
                  >
                    <Typography variant="body2" color="#1565c0">
                      <strong>Total Amount:</strong> ₹{order.total_amount || 0}
                    </Typography>
                    <Typography variant="body2" color="#1565c0">
                      <strong>Order Date:</strong> {formatDate(order.ordered_date)}
                    </Typography>
                  </Stack>
                </CardContent>
              </Card>
            );
          })
        )}
      </Box>
    </Box>
  );
};

export default OrdersPage;
