package com.example.smartappartment;

import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.os.Bundle;
import android.view.View;
import android.widget.Toast;

import androidx.appcompat.app.AppCompatActivity;

import com.example.smartappartment.databinding.ActivityLoginBinding;
import com.example.smartappartment.utils.SessionManager;

public class LoginActivity extends AppCompatActivity {

    private ActivityLoginBinding binding;
    private SessionManager sessionManager;
    private boolean isSignupMode = false;
    private SharedPreferences mockDb;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        binding = ActivityLoginBinding.inflate(getLayoutInflater());
        setContentView(binding.getRoot());

        sessionManager = new SessionManager(this);
        mockDb = getSharedPreferences("MockUsersDB", Context.MODE_PRIVATE);

        // Initialize default admin if not exists
        if (!mockDb.contains("admin@urbanrise.com")) {
            mockDb.edit()
                    .putString("admin@urbanrise.com", "admin123")
                    .putString("admin@urbanrise.com_name", "Admin")
                    .apply();
        }

        binding.btnLogin.setOnClickListener(v -> {
            if (isSignupMode) {
                handleSignup();
            } else {
                handleLogin();
            }
        });

        binding.tvToggleMode.setOnClickListener(v -> toggleMode());

        binding.tvSubmitComplaint.setOnClickListener(v -> {
            startActivity(new Intent(LoginActivity.this, ComplaintPublicActivity.class));
        });
    }

    private void toggleMode() {
        isSignupMode = !isSignupMode;
        if (isSignupMode) {
            binding.tvTitle.setText("Create Account");
            binding.tvSubtitle.setText("Join UrbanRise community");
            binding.etName.setVisibility(View.VISIBLE);
            binding.etConfirmPassword.setVisibility(View.VISIBLE);
            binding.btnLogin.setText("Complete Registration");
            binding.tvToggleMode.setText("Sign In");
            binding.tvForgotPassword.setVisibility(View.GONE);
        } else {
            binding.tvTitle.setText("Welcome Back");
            binding.tvSubtitle.setText("Sign in to your account");
            binding.etName.setVisibility(View.GONE);
            binding.etConfirmPassword.setVisibility(View.GONE);
            binding.btnLogin.setText("Login");
            binding.tvToggleMode.setText("Sign Up");
            binding.tvForgotPassword.setVisibility(View.VISIBLE);
        }
    }

    private void handleSignup() {
        String email = binding.etEmail.getText().toString().trim().toLowerCase();
        String name = binding.etName.getText().toString().trim();
        String pass = binding.etPassword.getText().toString().trim();
        String confirmPass = binding.etConfirmPassword.getText().toString().trim();

        if (email.isEmpty() || name.isEmpty() || pass.isEmpty() || confirmPass.isEmpty()) {
            Toast.makeText(this, "Please fill in all fields", Toast.LENGTH_SHORT).show();
            return;
        }

        if (!email.contains("@")) {
            binding.etEmail.setError("Please enter a valid email address");
            return;
        }

        if (!pass.equals(confirmPass)) {
            binding.etConfirmPassword.setError("Passwords do not match");
            return;
        }

        if (mockDb.contains(email)) {
            Toast.makeText(this, "Email already registered. Please sign in instead.", Toast.LENGTH_SHORT).show();
            return;
        }

        // Save new user
        mockDb.edit()
                .putString(email, pass)
                .putString(email + "_name", name)
                .apply();

        Toast.makeText(this, "Account created successfully! You can now log in.", Toast.LENGTH_LONG).show();

        // Switch to login view
        toggleMode();
        binding.etEmail.setText(email);
        binding.etPassword.setText("");
    }

    private void handleLogin() {
        String email = binding.etEmail.getText().toString().trim().toLowerCase();
        String pass = binding.etPassword.getText().toString().trim();

        if (email.isEmpty() || pass.isEmpty()) {
            Toast.makeText(this, "Please enter both email and password", Toast.LENGTH_SHORT).show();
            return;
        }

        if (!mockDb.contains(email)) {
            Toast.makeText(this, "Email not found. Please create an account to continue.", Toast.LENGTH_SHORT).show();
            return;
        }

        String savedPass = mockDb.getString(email, "");
        if (!savedPass.equals(pass)) {
            Toast.makeText(this, "Incorrect password. Please try again.", Toast.LENGTH_SHORT).show();
            return;
        }

        // Success
        String name = mockDb.getString(email + "_name", email.split("@")[0]);
        sessionManager.saveAuthToken("fake-jwt-token-12345");
        sessionManager.saveUserDetails("admin", email, name, "");

        Toast.makeText(this, "Login successful", Toast.LENGTH_SHORT).show();

        Intent intent = new Intent(LoginActivity.this, MainActivity.class);
        startActivity(intent);
        finish();
    }
}
