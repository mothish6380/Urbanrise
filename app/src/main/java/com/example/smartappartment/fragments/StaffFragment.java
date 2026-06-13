package com.example.smartappartment.fragments;

import android.app.AlertDialog;
import android.os.Bundle;
import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.widget.ArrayAdapter;
import android.widget.Button;
import android.widget.EditText;
import android.widget.Spinner;
import android.widget.Toast;

import androidx.annotation.NonNull;
import androidx.annotation.Nullable;
import androidx.fragment.app.Fragment;
import androidx.recyclerview.widget.LinearLayoutManager;

import com.example.smartappartment.R;
import com.example.smartappartment.adapters.StaffAdapter;
import com.example.smartappartment.api.ApiClient;
import com.example.smartappartment.api.ApiService;
import com.example.smartappartment.databinding.FragmentStaffBinding;
import com.example.smartappartment.models.Staff;

import java.util.List;

import retrofit2.Call;
import retrofit2.Callback;
import retrofit2.Response;

public class StaffFragment extends Fragment {

    private FragmentStaffBinding binding;
    private ApiService apiService;
    private StaffAdapter adapter;
    private String currentCategory = "Security";

    @Override
    public View onCreateView(@NonNull LayoutInflater inflater, ViewGroup container, Bundle savedInstanceState) {
        binding = FragmentStaffBinding.inflate(inflater, container, false);
        return binding.getRoot();
    }

    @Override
    public void onViewCreated(@NonNull View view, @Nullable Bundle savedInstanceState) {
        super.onViewCreated(view, savedInstanceState);

        apiService = ApiClient.getClient(requireContext()).create(ApiService.class);
        
        adapter = new StaffAdapter();
        binding.recyclerView.setLayoutManager(new LinearLayoutManager(requireContext()));
        binding.recyclerView.setAdapter(adapter);

        binding.swipeRefresh.setOnRefreshListener(this::fetchStaff);
        
        binding.btnAddStaff.setOnClickListener(v -> showAddStaffDialog());

        setupTabs();
        fetchStaff();
    }

    private void setupTabs() {
        binding.tabSecurity.setOnClickListener(v -> {
            updateTabUI(binding.tabSecurity, "Security");
        });
        binding.tabHousekeeping.setOnClickListener(v -> {
            updateTabUI(binding.tabHousekeeping, "Housekeeping");
        });
        binding.tabMaintenance.setOnClickListener(v -> {
            updateTabUI(binding.tabMaintenance, "Maintenance");
        });
    }

    private void updateTabUI(View selectedTab, String category) {
        binding.tabSecurity.setBackgroundResource(R.drawable.rounded_card);
        binding.tabHousekeeping.setBackgroundResource(R.drawable.rounded_card);
        binding.tabMaintenance.setBackgroundResource(R.drawable.rounded_card);

        selectedTab.setBackgroundResource(R.drawable.rounded_input);
        currentCategory = category;
        fetchStaff();
    }

    private void fetchStaff() {
        binding.progressBar.setVisibility(View.VISIBLE);
        
        // Fetch all staff for now and filter locally, or pass category if API supports it well
        apiService.getStaff().enqueue(new Callback<List<Staff>>() {
            @Override
            public void onResponse(@NonNull Call<List<Staff>> call, @NonNull Response<List<Staff>> response) {
                binding.progressBar.setVisibility(View.GONE);
                binding.swipeRefresh.setRefreshing(false);
                
                if (response.isSuccessful() && response.body() != null) {
                    List<Staff> allStaff = response.body();
                    // simple client side filtering for demo
                    java.util.List<Staff> filtered = new java.util.ArrayList<>();
                    for (Staff s : allStaff) {
                        if (currentCategory.equals(s.getCategory())) {
                            filtered.add(s);
                        }
                    }
                    adapter.setStaffList(filtered);
                } else {
                    Toast.makeText(requireContext(), "Failed to load staff", Toast.LENGTH_SHORT).show();
                }
            }

            @Override
            public void onFailure(@NonNull Call<List<Staff>> call, @NonNull Throwable t) {
                binding.progressBar.setVisibility(View.GONE);
                binding.swipeRefresh.setRefreshing(false);
                Toast.makeText(requireContext(), "Error: " + t.getMessage(), Toast.LENGTH_SHORT).show();
            }
        });
    }

    private void showAddStaffDialog() {
        AlertDialog.Builder builder = new AlertDialog.Builder(requireContext());
        View dialogView = getLayoutInflater().inflate(R.layout.dialog_add_staff, null);
        builder.setView(dialogView);
        AlertDialog dialog = builder.create();

        EditText etName = dialogView.findViewById(R.id.etName);
        EditText etRole = dialogView.findViewById(R.id.etRole);
        EditText etContact = dialogView.findViewById(R.id.etContact);
        Spinner spCategory = dialogView.findViewById(R.id.spCategory);
        Button btnCancel = dialogView.findViewById(R.id.btnCancel);
        Button btnSave = dialogView.findViewById(R.id.btnSave);

        String[] categories = {"Security", "Housekeeping", "Maintenance"};
        ArrayAdapter<String> spinAdapter = new ArrayAdapter<>(requireContext(), android.R.layout.simple_spinner_item, categories);
        spinAdapter.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item);
        spCategory.setAdapter(spinAdapter);

        btnCancel.setOnClickListener(v -> dialog.dismiss());
        btnSave.setOnClickListener(v -> {
            String name = etName.getText().toString();
            String role = etRole.getText().toString();
            String contact = etContact.getText().toString();
            String category = spCategory.getSelectedItem().toString();

            if (!name.isEmpty() && !role.isEmpty()) {
                Staff newStaff = new Staff();
                newStaff.setName(name);
                newStaff.setRole(role);
                newStaff.setContact(contact);
                newStaff.setCategory(category);
                
                btnSave.setEnabled(false);
                apiService.createStaff(newStaff).enqueue(new Callback<Staff>() {
                    @Override
                    public void onResponse(@NonNull Call<Staff> call, @NonNull Response<Staff> response) {
                        dialog.dismiss();
                        if (response.isSuccessful()) {
                            Toast.makeText(requireContext(), "Staff added successfully", Toast.LENGTH_SHORT).show();
                            fetchStaff();
                        } else {
                            Toast.makeText(requireContext(), "Failed to add staff", Toast.LENGTH_SHORT).show();
                        }
                    }

                    @Override
                    public void onFailure(@NonNull Call<Staff> call, @NonNull Throwable t) {
                        dialog.dismiss();
                        Toast.makeText(requireContext(), "Error: " + t.getMessage(), Toast.LENGTH_SHORT).show();
                    }
                });
            } else {
                Toast.makeText(requireContext(), "Please fill details", Toast.LENGTH_SHORT).show();
            }
        });

        dialog.show();
    }

    @Override
    public void onDestroyView() {
        super.onDestroyView();
        binding = null;
    }
}
