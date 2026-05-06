"""
Authentication Service
Gestión simple de usuarios y sesiones con contraseñas
"""

import json
import os
import hashlib
from datetime import datetime
from typing import Dict, Tuple


class AuthService:
    """Servicio de autenticación de usuarios"""
    
    def __init__(self, users_file: str = "users.json"):
        self.users_file = users_file
        self.users = self._load_users()
        self._ensure_default_user()
    
    def _load_users(self) -> Dict:
        """Carga usuarios desde archivo JSON"""
        if os.path.exists(self.users_file):
            try:
                with open(self.users_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return {}
        return {}
    
    def _save_users(self):
        """Guarda usuarios en JSON"""
        with open(self.users_file, 'w', encoding='utf-8') as f:
            json.dump(self.users, f, ensure_ascii=False, indent=2)
    
    def _ensure_default_user(self):
        """Crea usuario por defecto si no existe"""
        if not self.users:
            # Usuario por defecto: admin / admin123
            self.register_user("admin", "admin123")
    
    def _hash_password(self, password: str) -> str:
        """Hashea la contraseña con SHA256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def register_user(self, username: str, password: str) -> Tuple[bool, str]:
        """Registra un nuevo usuario"""
        if username in self.users:
            return False, "El usuario ya existe"
        
        if len(password) < 4:
            return False, "La contraseña debe tener al menos 4 caracteres"
        
        self.users[username] = {
            "password_hash": self._hash_password(password),
            "created_at": datetime.now().isoformat(),
            "last_login": None
        }
        self._save_users()
        return True, f"Usuario {username} creado exitosamente"
    
    def authenticate(self, username: str, password: str) -> Tuple[bool, str]:
        """Valida credenciales de usuario"""
        if username not in self.users:
            return False, "Usuario no encontrado"
        
        password_hash = self._hash_password(password)
        if self.users[username]["password_hash"] != password_hash:
            return False, "Contraseña incorrecta"
        
        # Actualizar último login
        self.users[username]["last_login"] = datetime.now().isoformat()
        self._save_users()
        
        return True, "Login exitoso"
    
    def change_password(self, username: str, old_password: str, new_password: str) -> Tuple[bool, str]:
        """Cambia la contraseña de un usuario"""
        # Primero verificar credenciales actuales
        auth_ok, auth_msg = self.authenticate(username, old_password)
        if not auth_ok:
            return False, "Contraseña actual incorrecta"
        
        if len(new_password) < 4:
            return False, "La nueva contraseña debe tener al menos 4 caracteres"
        
        # Cambiar contraseña
        self.users[username]["password_hash"] = self._hash_password(new_password)
        self._save_users()
        
        return True, "Contraseña actualizada exitosamente"
    
    def get_user_info(self, username: str) -> Dict:
        """Obtiene información del usuario"""
        if username not in self.users:
            return {}
        
        user = self.users[username]
        return {
            "username": username,
            "created_at": user["created_at"],
            "last_login": user["last_login"]
        }
    
    def list_users(self) -> list:
        """Lista todos los usuarios"""
        return list(self.users.keys())
    
    def delete_user(self, username: str, admin_password: str = None) -> Tuple[bool, str]:
        """Elimina un usuario (requiere ser admin o tener contraseña)"""
        if username not in self.users:
            return False, "Usuario no encontrado"
        
        if username == "admin" and admin_password:
            # Validar contraseña admin
            auth_ok, _ = self.authenticate("admin", admin_password)
            if not auth_ok:
                return False, "Contraseña admin incorrecta"
        
        del self.users[username]
        self._save_users()
        
        return True, f"Usuario {username} eliminado"
