package com.example.smartappartment.fragments;

import android.app.AlertDialog;
import android.os.Bundle;
import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.widget.Button;
import android.widget.EditText;
import android.widget.Toast;

import androidx.annotation.NonNull;
import androidx.annotation.Nullable;
import androidx.fragment.app.Fragment;
import androidx.recyclerview.widget.LinearLayoutManager;

import com.example.smartappartment.R;
import com.example.smartappartment.adapters.GuestPassAdapter;
import com.example.smartappartment.api.ApiClient;
import com.example.smartappartment.api.ApiService;
import com.example.smartappartment.databinding.FragmentGuestPassBinding;
import com.example.smartappartment.models.GuestPass;

import java.util.List;

import retrofit2.Call;
import retrofit2.Callback;
import retrofit2.Response;

public class GuestPassFragment extends Fragment {

    private FragmentGuestPassBinding binding;
    private ApiService apiService;
    private GuestPassAdapter adapter;

    @Override
    public View onCreateView(@NonNull LayoutInflater inflater, ViewGroup container, Bundle savedInstanceState) {
        binding = FragmentGuestPassBinding.inflate(inflater, container, false);
        return binding.getRoot();
    }

    @Override
    public void onViewCreated(@NonNull View view, @Nullable Bundle savedInstanceState) {
        super.onViewCreated(view, savedInstanceState);

        apiService = ApiClient.getClient(requireContext()).create(ApiService.class);
        
        adapter = new GuestPassAdapter();
        binding.recyclerView.setLayoutManager(new LinearLayoutManager(requireContext()));
        binding.recyclerView.setAdapter(adapter);

        binding.swipeRefresh.setOnRefreshListener(this::fetchGuestPasses);
        
        binding.btnGeneratePass.setOnClickListener(v -> showGeneratePassDialog());

        fetchGuestPasses();
    }

    private void fetchGuestPasses() {
        binding.progressBar.setVisibility(View.VISIBLE);
        
        apiService.getGuestPasses().enqueue(new Callback<List<GuestPass>>() {
            @Override
            public void onResponse(@NonNull Call<List<GuestPass>> call, @NonNull Response<List<GuestPass>> response) {
                binding.progressBar.setVisibility(View.GONE);
                binding.swipeRefresh.setRefreshing(false);
                
                if (response.isSuccessful() && response.body() != null) {
                    adapter.setGuestPasses(response.body());
                } else {
                    Toast.makeText(requireContext(), "Failed to load guest passes", Toast.LENGTH_SHORT).show();
                }
            }

            @Override
            public void onFailure(@NonNull Call<List<GuestPass>> call, @NonNull Throwable t) {
                binding.progressBar.setVisibility(View.GONE);
                binding.swipeRefresh.setRefreshing(false);
                Toast.makeText(requireContext(), "Error: " + t.getMessage(), Toast.LENGTH_SHORT).show();
            }
        });
    }

    private void showGeneratePassDialog() {
        AlertDialog.Builder builder = new AlertDialog.Builder(requireContext());
        View dialogView = getLayoutInflater().inflate(R.layout.dialog_guest_pass, null);
        builder.setView(dialogView);
        AlertDialog dialog = builder.create();

        EditText etName = dialogView.findViewById(R.id.etName);
        EditText etEmail = dialogView.findViewById(R.id.etEmail);
        EditText etPhone = dialogView.findViewById(R.id.etPhone);
        EditText etUnit = dialogView.findViewById(R.id.etUnit);
        Button btnCancel = dialogView.findViewById(R.id.btnCancel);
        Button btnGenerate = dialogView.findViewById(R.id.btnGenerate);

        btnCancel.setOnClickListener(v -> dialog.dismiss());
        btnGenerate.setOnClickListener(v -> {
            String name = etName.getText().toString();
            String email = etEmail.getText().toString();
            String phone = etPhone.getText().toString();
            String unit = etUnit.getText().toString();

            if (!name.isEmpty() && !unit.isEmpty()) {
                GuestPass pass = new GuestPass();
                pass.setGuest(name);
                pass.setEmail(email);
                pass.setPhone(phone);
                pass.setUnit(unit);
                pass.setStatus("Active");
                pass.setCode(String.valueOf((int)(Math.random() * 9000) + 1000));
                
                btnGenerate.setEnabled(false);
                apiService.createGuestPass(pass).enqueue(new Callback<GuestPass>() {
                    @Override
                    public void onResponse(@NonNull Call<GuestPass> call, @NonNull Response<GuestPass> response) {
                        dialog.dismiss();
                        if (response.isSuccessful()) {
                            Toast.makeText(requireContext(), "Pass Generated Successfully", Toast.LENGTH_SHORT).show();
                            fetchGuestPasses();
                        } else {
                            Toast.makeText(requireContext(), "Failed to generate pass", Toast.LENGTH_SHORT).show();
                        }
                    }

                    @Override
                    public void onFailure(@NonNull Call<GuestPass> call, @NonNull Throwable t) {
                        dialog.dismiss();
                        Toast.makeText(requireContext(), "Error: " + t.getMessage(), Toast.LENGTH_SHORT).show();
                    }
                });
            } else {
                Toast.makeText(requireContext(), "Please fill required details", Toast.LENGTH_SHORT).show();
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
