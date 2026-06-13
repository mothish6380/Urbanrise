package com.example.smartappartment;

import android.content.Intent;
import android.os.Bundle;
import android.view.View;
import android.widget.Toast;

import androidx.annotation.NonNull;
import androidx.appcompat.app.AppCompatActivity;

import com.example.smartappartment.api.ApiClient;
import com.example.smartappartment.api.ApiService;
import com.example.smartappartment.databinding.ActivityLoginBinding;
import com.example.smartappartment.models.GenericResponse;
import com.example.smartappartment.models.LoginResponse;
import com.example.smartappartment.models.OtpRequest;
import com.example.smartappartment.utils.SessionManager;

import retrofit2.Call;
import retrofit2.Callback;
import retrofit2.Response;

public class LoginActivity extends AppCompatActivity {

    private ActivityLoginBinding binding;
    private ApiService apiService;
    private SessionManager sessionManager;
    private boolean isOtpSent = false;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        binding = ActivityLoginBinding.inflate(getLayoutInflater());
        setContentView(binding.getRoot());

        apiService = ApiClient.getClient(this).create(ApiService.class);
        sessionManager = new SessionManager(this);

        binding.btnLogin.setOnClickListener(v -> handleLogin());
        
        binding.tvSubmitComplaint.setOnClickListener(v -> {
            startActivity(new Intent(LoginActivity.this, ComplaintPublicActivity.class));
        });
    }

    private void handleLogin() {
        String email = binding.etEmail.getText().toString().trim();
        
        if (email.isEmpty()) {
            binding.etEmail.setError("Email is required");
            return;
        }

        if (!isOtpSent) {
            // First step: Request OTP
            sendOtp(email);
        } else {
            // Second step: Verify OTP
            String otp = binding.etOtp.getText().toString().trim();
            if (otp.isEmpty()) {
                binding.etOtp.setError("OTP is required");
                return;
            }
            verifyOtp(email, otp);
        }
    }

    private void sendOtp(String email) {
        binding.btnLogin.setEnabled(false);
        binding.btnLogin.setText("Sending OTP...");

        apiService.sendOtp(new OtpRequest(email)).enqueue(new Callback<GenericResponse>() {
            @Override
            public void onResponse(@NonNull Call<GenericResponse> call, @NonNull Response<GenericResponse> response) {
                binding.btnLogin.setEnabled(true);
                if (response.isSuccessful() && response.body() != null) {
                    Toast.makeText(LoginActivity.this, response.body().getMessage(), Toast.LENGTH_SHORT).show();
                    isOtpSent = true;
                    binding.etPassword.setVisibility(View.GONE);
                    binding.etOtp.setVisibility(View.VISIBLE);
                    binding.btnLogin.setText("Verify & Login");
                } else {
                    Toast.makeText(LoginActivity.this, "Failed to send OTP", Toast.LENGTH_SHORT).show();
                    binding.btnLogin.setText("Login");
                }
            }

            @Override
            public void onFailure(@NonNull Call<GenericResponse> call, @NonNull Throwable t) {
                binding.btnLogin.setEnabled(true);
                binding.btnLogin.setText("Login");
                Toast.makeText(LoginActivity.this, "Network error: " + t.getMessage(), Toast.LENGTH_SHORT).show();
            }
        });
    }

    private void verifyOtp(String email, String otp) {
        binding.btnLogin.setEnabled(false);
        binding.btnLogin.setText("Verifying...");

        apiService.verifyOtp(new OtpRequest(email, otp)).enqueue(new Callback<LoginResponse>() {
            @Override
            public void onResponse(@NonNull Call<LoginResponse> call, @NonNull Response<LoginResponse> response) {
                binding.btnLogin.setEnabled(true);
                if (response.isSuccessful() && response.body() != null) {
                    // Save token
                    sessionManager.saveAuthToken(response.body().getToken());
                    // Extract basic info from email for now as we don't have user object
                    String username = email.split("@")[0];
                    sessionManager.saveUserDetails("admin", username, username, "");
                    
                    Toast.makeText(LoginActivity.this, "Login successful", Toast.LENGTH_SHORT).show();
                    
                    Intent intent = new Intent(LoginActivity.this, MainActivity.class);
                    startActivity(intent);
                    finish();
                } else {
                    Toast.makeText(LoginActivity.this, "Invalid OTP", Toast.LENGTH_SHORT).show();
                    binding.btnLogin.setText("Verify & Login");
                }
            }

            @Override
            public void onFailure(@NonNull Call<LoginResponse> call, @NonNull Throwable t) {
                binding.btnLogin.setEnabled(true);
                binding.btnLogin.setText("Verify & Login");
                Toast.makeText(LoginActivity.this, "Network error: " + t.getMessage(), Toast.LENGTH_SHORT).show();
            }
        });
    }
}
