import express from 'express';
import bcrypt from 'bcrypt';

const app = express();
app.use(express.json());

const users = [];

app.post('/register', async (req, res) => {
  const { username, password } = req.body;
  if (!username || !password) {
    return res.status(400).json({ error: 'username and password required' });
  }
  if (users.find(u => u.username === username)) {
    return res.status(409).json({ error: 'user exists' });
  }
  const hash = await bcrypt.hash(password, 10);
  users.push({ username, password: hash });
  res.status(201).json({ username });
});

export default app;
