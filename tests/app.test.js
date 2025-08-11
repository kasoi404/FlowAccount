import test from 'node:test';
import assert from 'node:assert/strict';
import request from 'supertest';
import app from '../src/app.js';

test('registers new user', async () => {
  const res = await request(app)
    .post('/register')
    .send({ username: 'alice', password: 'secret' })
    .expect(201);
  assert.equal(res.body.username, 'alice');
});

test('prevents duplicate user', async () => {
  await request(app)
    .post('/register')
    .send({ username: 'bob', password: 'pass' })
    .expect(201);
  const res = await request(app)
    .post('/register')
    .send({ username: 'bob', password: 'pass' });
  assert.equal(res.status, 409);
});
