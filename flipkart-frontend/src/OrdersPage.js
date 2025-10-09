import React, { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import api from "./api";

function OrdersPage() {
  const { userId } = useParams();
  const [orders, setOrders] = useState([]);

  useEffect(() => {
    fetchOrders();
  }, []);

  const fetchOrders = async () => {
    try {
      const res = await api.get("orders/");
      // Optionally, filter orders based on userId
      setOrders(res.data.orders);
    } catch (error) {
      console.error(error);
    }
  };

  return (
    <div style={{ padding: 30 }}>
      <h2>Orders for User {userId}</h2>
      <ul>
        {orders.map((order) => (
          <li key={order.order_id}>
            <strong>{order.order_id}</strong> - {order.status}
            <ul>
              {order.products.map((p, index) => (
                <li key={index}>
                  {p.product_name} - {p.price} x {p.quantity}
                </li>
              ))}
            </ul>
          </li>
        ))}
      </ul>
    </div>
  );
}

export default OrdersPage;
