
import axios from "axios";
const API_BASE = process.env.REACT_APP_API_BASE || "http://localhost:5000";

export function predict(payload) {
  return axios.post(`${API_BASE}/predict`, payload).then(r => r.data);
}
