// Base path for all API calls — mirrors the Vite `base` setting.
// In dev (base '/') this is '', in production (base '/energy/') this is '/energy'.
export const API_BASE = import.meta.env.BASE_URL.replace(/\/$/, '');
