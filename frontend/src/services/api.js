import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "http://127.0.0.1:8000",
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("access_token");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  if (config.data instanceof FormData) {
    delete config.headers["Content-Type"];
  } else if (config.data && typeof config.data === "object") {
    config.headers["Content-Type"] = "application/json";
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401 && localStorage.getItem("access_token")) {
      localStorage.removeItem("access_token");
      window.dispatchEvent(new Event("pharmadms:unauthorized"));
    }
    return Promise.reject(error);
  }
);

export const errorMessage = (error) =>
  error.response?.data?.detail || error.message || "Something went wrong";

export default api;
