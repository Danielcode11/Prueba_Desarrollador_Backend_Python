# (opcional para tests)
class UsersMem:
    def __init__(self): self.db = {}

    def get(self, uid): return self.db.get(uid)

    def create_if_absent(self, uid, name, email, phone, notif_preference="email", initial_balance=500_000):
        self.db.setdefault(uid, {"userId": uid, "name": name, "email": email, "phone": phone,
                                 "notifPreference": notif_preference, "balance": initial_balance})
        return self.db[uid]

    def update_balance(self, uid, delta):
        it = self.db[uid];
        new = it["balance"] + delta
        if new < 0: raise ValueError("Saldo insuficiente")
        it["balance"] = new;
        return it
