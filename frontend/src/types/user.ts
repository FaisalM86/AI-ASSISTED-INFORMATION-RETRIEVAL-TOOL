export type User = {
  id: string;
  username: string;
  email: string;
  role: 'admin' | 'user';
  created_at: string;
};

export type LoginRequest = {
  username: string;
  password: string;
};

export type LoginResponse = {
  access_token: string;
  token_type: string;
  user?: User;
};
