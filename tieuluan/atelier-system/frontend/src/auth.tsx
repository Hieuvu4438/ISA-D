import { createContext, useContext, useEffect, useState } from "react";
import type { ReactNode } from "react";
import type { User } from "./types";
import { api, setCsrf } from "./api";
type Auth = {
  user: User | null;
  ready: boolean;
  setSession: (session: { user: User; csrf: string }) => void;
  logout: () => Promise<void>;
};
const Context = createContext<Auth>({
  user: null,
  ready: false,
  setSession: () => {},
  logout: async () => {},
});
export const useAuth = () => useContext(Context);
export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null),
    [ready, setReady] = useState(false);
  function setSession(session: { user: User; csrf: string }) {
    setUser(session.user);
    setCsrf(session.csrf);
  }
  useEffect(() => {
    api<{ user: User; csrf: string }>("/auth/me")
      .then(setSession)
      .catch(() => setUser(null))
      .finally(() => setReady(true));
  }, []);
  const logout = async () => {
    await api("/auth/logout", "POST");
    setUser(null);
    setCsrf("");
  };
  return (
    <Context.Provider value={{ user, ready, setSession, logout }}>
      {children}
    </Context.Provider>
  );
}
