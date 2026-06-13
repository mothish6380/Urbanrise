package com.example.smartappartment.fragments;

import android.content.Intent;
import android.os.Bundle;
import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.widget.Toast;

import androidx.annotation.NonNull;
import androidx.annotation.Nullable;
import androidx.fragment.app.Fragment;

import com.example.smartappartment.LoginActivity;
import com.example.smartappartment.databinding.FragmentProfileBinding;
import com.example.smartappartment.utils.SessionManager;

public class ProfileFragment extends Fragment {

    private FragmentProfileBinding binding;
    private SessionManager sessionManager;

    @Override
    public View onCreateView(@NonNull LayoutInflater inflater, ViewGroup container, Bundle savedInstanceState) {
        binding = FragmentProfileBinding.inflate(inflater, container, false);
        return binding.getRoot();
    }

    @Override
    public void onViewCreated(@NonNull View view, @Nullable Bundle savedInstanceState) {
        super.onViewCreated(view, savedInstanceState);

        sessionManager = new SessionManager(requireContext());

        loadProfileData();

        binding.btnSave.setOnClickListener(v -> saveProfile());
        binding.btnLogout.setOnClickListener(v -> logout());
    }

    private void loadProfileData() {
        String name = sessionManager.getFullname();
        String role = sessionManager.getRole();
        String phone = sessionManager.getPhone();

        binding.tvName.setText(name);
        binding.tvRole.setText(role.substring(0, 1).toUpperCase() + role.substring(1));
        
        if (!name.isEmpty()) {
            binding.tvAvatar.setText(name.substring(0, 1).toUpperCase());
            binding.etFullName.setText(name);
        }
        
        if (phone != null && !phone.isEmpty()) {
            binding.etPhone.setText(phone);
        }
    }

    private void saveProfile() {
        String fullName = binding.etFullName.getText().toString().trim();
        String phone = binding.etPhone.getText().toString().trim();

        if (fullName.isEmpty()) {
            Toast.makeText(requireContext(), "Name cannot be empty", Toast.LENGTH_SHORT).show();
            return;
        }

        sessionManager.updateProfileDetails(fullName, phone);
        
        binding.tvName.setText(fullName);
        binding.tvAvatar.setText(fullName.substring(0, 1).toUpperCase());
        
        Toast.makeText(requireContext(), "Profile updated", Toast.LENGTH_SHORT).show();
    }

    private void logout() {
        sessionManager.logout();
        Intent intent = new Intent(requireActivity(), LoginActivity.class);
        intent.setFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TASK);
        startActivity(intent);
        requireActivity().finish();
    }

    @Override
    public void onDestroyView() {
        super.onDestroyView();
        binding = null;
    }
}
