# Lesson 2: Protos & API Design

## Objective

Learn Protocol Buffer best practices: package naming, field numbering, optional vs repeated fields, and how to make backward-compatible changes.

## Concepts

### Package Naming

Packages organize your protos and prevent naming conflicts:

```protobuf
package payments.v1;
```

**Best practices:**
- Use reverse domain notation: `com.company.service.v1`
- Include version (`v1`, `v2`) for API evolution
- Keep package names consistent across related protos

### Field Numbering

**Critical rule:** Field numbers are permanent identifiers. Once used, never change or reuse!

```protobuf
message User {
  string user_id = 1;    // Field number 1
  string email = 2;      // Field number 2
  string name = 3;       // Field number 3
}
```

**Rules:**
- Use 1-15 for frequently used fields (1 byte encoding)
- Use 16-2047 for less common fields (2 bytes)
- Reserved numbers: 19000-19999 (protobuf internal)
- Never reuse deleted field numbers (use `reserved`)

### Optional vs Repeated

- **Optional**: Field may be present (0 or 1 times)
- **Repeated**: Field may appear multiple times (0 to N)

In proto3, all fields are optional by default. Use `repeated` for lists:

```protobuf
message User {
  string email = 1;                    // Optional (0 or 1)
  repeated string tags = 2;            // List (0 to N)
}
```

### Backward Compatibility

gRPC APIs must evolve without breaking clients. Key principles:

1. **Add new fields**: Always safe (old clients ignore them)
2. **Never change field numbers**: Breaks compatibility
3. **Never change field types**: Breaks serialization
4. **Use reserved for deleted fields**: Prevents accidental reuse

## Tasks

### Task 1: Examine Current Proto

Look at `proto/user.proto`:

```protobuf
message User {
  string user_id = 1;
  string email = 2;
  string name = 3;
  int64 created_at = 4;
}
```

### Task 2: Add a New Field (Backward Compatible)

Add a `phone` field to the `User` message:

```protobuf
message User {
  string user_id = 1;
  string email = 2;
  string name = 3;
  int64 created_at = 4;
  string phone = 5;  // NEW: Backward compatible addition
}
```

**Why is this safe?**
- Old clients don't know about field 5, so they ignore it
- New clients can read field 5 if present
- Field defaults to empty string if not set

### Task 3: Regenerate Code

After modifying the proto:

```bash
make gen
```

**Important:** Existing code continues to work! The new field is optional.

### Task 4: Update Server to Use New Field

Modify `services/user_service/service.py` to accept phone:

```python
def create_user(self, email: str, name: str, phone: str = "") -> user_pb2.User:
    user = user_pb2.User(
        user_id=user_id,
        email=email,
        name=name,
        created_at=int(time.time()),
        phone=phone,  # NEW
    )
    return user
```

### Task 5: Test Backward Compatibility

Create a test that verifies old clients still work:

```python
# Old client (doesn't know about phone)
user = client.create_user(email="bob@example.com", name="Bob")
assert user.email == "bob@example.com"
assert user.phone == ""  # Default value

# New client (uses phone)
user = client.create_user(email="carol@example.com", name="Carol", phone="+1234567890")
assert user.phone == "+1234567890"
```

### Task 6: Use Repeated Fields

Add a `tags` field to `User` (repeated):

```protobuf
message User {
  // ... existing fields ...
  repeated string tags = 6;  // List of tags
}
```

In Python:
```python
user.tags.append("premium")
user.tags.append("verified")
```

## Expected Output

After adding the phone field and regenerating:

```bash
$ make gen
Generating Python code from proto files...
Proto code generation complete!

$ python -c "from generated.proto import user_pb2; u = user_pb2.User(); print(u.phone)"
# Empty string (default)
```

## Validation

```bash
make lesson-2
```

## Common Pitfalls

1. **Reusing field numbers**: Causes data corruption
2. **Changing field types**: Breaks deserialization
3. **Forgetting to regenerate**: Old code won't see new fields
4. **Not using reserved**: Risk of accidental reuse

### Break Me Exercise

Try this (and see why it breaks):

```protobuf
message User {
  string user_id = 1;
  string email = 2;
  string name = 3;
  int64 created_at = 4;
  string phone = 2;  // ERROR: Reusing field number 2!
}
```

**What happens?**
- Proto compiler error: field number already used
- Even if it compiled, data corruption would occur

## Key Takeaways

- Field numbers are permanent - never change or reuse
- Add new fields = backward compatible
- Use `reserved` for deleted fields
- `repeated` for lists/arrays
- Always regenerate code after proto changes

## Next Steps

Proceed to [Lesson 3: Deadlines & Cancellation](lesson-03-deadlines-cancellation.md) to learn about timeouts and cancellation.
