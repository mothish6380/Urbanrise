package com.example.smartappartment;

import android.os.Bundle;
import android.view.View;
import android.widget.ArrayAdapter;
import android.widget.Toast;

import androidx.annotation.NonNull;
import androidx.appcompat.app.AppCompatActivity;

import com.example.smartappartment.api.ApiClient;
import com.example.smartappartment.api.ApiService;
import com.example.smartappartment.databinding.ActivityComplaintPublicBinding;
import com.example.smartappartment.models.Complaint;

import retrofit2.Call;
import retrofit2.Callback;
import retrofit2.Response;

public class ComplaintPublicActivity extends AppCompatActivity {

    private ActivityComplaintPublicBinding binding;
    private ApiService apiService;
    private String[] categories = {"Plumbing", "Electrical", "Carpentry", "Cleaning", "Pest Control", "Security", "Other"};

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        binding = ActivityComplaintPublicBinding.inflate(getLayoutInflater());
        setContentView(binding.getRoot());

        apiService = ApiClient.getClient(this).create(ApiService.class);

        binding.btnBack.setOnClickListener(v -> finish());
        
        ArrayAdapter<String> adapter = new ArrayAdapter<>(this, android.R.layout.simple_spinner_item, categories);
        adapter.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item);
        binding.spCategory.setAdapter(adapter);
        
        binding.btnSubmit.setOnClickListener(v -> submitComplaint());
    }

    private void submitComplaint() {
        String name = binding.etName.getText().toString().trim();
        String unit = binding.etUnit.getText().toString().trim();
        String title = binding.etTitle.getText().toString().trim();
        String desc = binding.etDesc.getText().toString().trim();
        String category = binding.spCategory.getSelectedItem().toString();

        if (name.isEmpty() || unit.isEmpty() || title.isEmpty() || desc.isEmpty()) {
            Toast.makeText(this, "Please fill all fields", Toast.LENGTH_SHORT).show();
            return;
        }

        binding.btnSubmit.setEnabled(false);
        binding.btnSubmit.setText("Submitting...");

        Complaint complaint = new Complaint();
        complaint.setResident(name);
        complaint.setUnit(unit);
        complaint.setTitle(title);
        complaint.setDesc(desc);
        complaint.setCategory(category);
        complaint.setSeverity("Medium"); // Default
        complaint.setStatus("Pending");
        // Date is handled by backend

        apiService.createComplaint(complaint).enqueue(new Callback<Complaint>() {
            @Override
            public void onResponse(@NonNull Call<Complaint> call, @NonNull Response<Complaint> response) {
                if (response.isSuccessful() && response.body() != null) {
                    Toast.makeText(ComplaintPublicActivity.this, "Complaint submitted successfully", Toast.LENGTH_LONG).show();
                    finish();
                } else {
                    binding.btnSubmit.setEnabled(true);
                    binding.btnSubmit.setText("Submit Complaint");
                    Toast.makeText(ComplaintPublicActivity.this, "Failed to submit", Toast.LENGTH_SHORT).show();
                }
            }

            @Override
            public void onFailure(@NonNull Call<Complaint> call, @NonNull Throwable t) {
                binding.btnSubmit.setEnabled(true);
                binding.btnSubmit.setText("Submit Complaint");
                Toast.makeText(ComplaintPublicActivity.this, "Error: " + t.getMessage(), Toast.LENGTH_SHORT).show();
            }
        });
    }
}
