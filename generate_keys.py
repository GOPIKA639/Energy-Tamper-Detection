from nacl.signing import SigningKey


sk = SigningKey.generate()


with open("private.key", "wb") as f:
    f.write(sk.encode())

with open("public.key", "wb") as f:
    f.write(sk.verify_key.encode())

print("Keys generated: private.key & public.key")
