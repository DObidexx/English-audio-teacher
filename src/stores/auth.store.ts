"use client";

import { create } from "zustand";
import type { User, AuthTokens } from "@/types/user";
import { apiClient } from "@/services/api-client";

interface AuthState {
  user: User | null;
  tokens: AuthTokens | null;
  isLoading: boolean;
  isAuthenticated: boolean;

  login: (email: string, password: string) => Promise<void>;
  register: (
    email: string,
    password: string,
    displayName: string
  ) => Promise<void>;
  logout: () => void;
  refreshToken: () => Promise<void>;
  setUser: (user: User) => void;
}

export const useAuthStore = create<AuthState>((set, get) => ({
  user: null,
  tokens: null,
  isLoading: false,
  isAuthenticated: false,

  login: async (email: string, password: string) => {
    set({ isLoading: true });
    try {
      const res = await apiClient.post<{ user: User; tokens: AuthTokens }>(
        "/api/v1/auth/login",
        { email, password }
      );
      const { user, tokens } = res.data;
      localStorage.setItem("access_token", tokens.accessToken);
      localStorage.setItem("refresh_token", tokens.refreshToken);
      set({ user, tokens, isAuthenticated: true, isLoading: false });
    } catch (error) {
      set({ isLoading: false });
      throw error;
    }
  },

  register: async (email, password, displayName) => {
    set({ isLoading: true });
    try {
      const res = await apiClient.post<{ user: User; tokens: AuthTokens }>(
        "/api/v1/auth/register",
        { email, password, displayName }
      );
      const { user, tokens } = res.data;
      localStorage.setItem("access_token", tokens.accessToken);
      localStorage.setItem("refresh_token", tokens.refreshToken);
      set({ user, tokens, isAuthenticated: true, isLoading: false });
    } catch (error) {
      set({ isLoading: false });
      throw error;
    }
  },

  logout: () => {
    localStorage.removeItem("access_token");
    localStorage.removeItem("refresh_token");
    set({ user: null, tokens: null, isAuthenticated: false });
  },

  refreshToken: async () => {
    const refreshToken = localStorage.getItem("refresh_token");
    if (!refreshToken) {
      get().logout();
      return;
    }
    try {
      const res = await apiClient.post<AuthTokens>("/api/v1/auth/refresh", {
        refresh_token: refreshToken,
      });
      const tokens = res.data;
      localStorage.setItem("access_token", tokens.accessToken);
      localStorage.setItem("refresh_token", tokens.refreshToken);
      set({ tokens });
    } catch {
      get().logout();
    }
  },

  setUser: (user) => set({ user }),
}));
