package com.example.smartappartment.fragments;

import android.app.DatePickerDialog;
import android.os.Bundle;
import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.content.Intent;
import android.widget.ArrayAdapter;
import android.widget.EditText;
import android.widget.Spinner;
import android.widget.TextView;
import android.widget.Toast;

import androidx.annotation.NonNull;
import androidx.annotation.Nullable;
import androidx.fragment.app.Fragment;
import androidx.recyclerview.widget.LinearLayoutManager;

import com.example.smartappartment.R;
import com.example.smartappartment.adapters.AttendanceAdapter;
import com.example.smartappartment.api.ApiClient;
import com.example.smartappartment.api.ApiService;
import com.example.smartappartment.databinding.FragmentAttendanceBinding;
import com.example.smartappartment.models.Staff;

import java.io.File;
import java.text.SimpleDateFormat;
import java.util.ArrayList;
import java.util.Calendar;
import java.util.List;
import java.util.Locale;

import retrofit2.Call;
import retrofit2.Callback;
import retrofit2.Response;

public class AttendanceFragment extends Fragment {

    private FragmentAttendanceBinding binding;
    private ApiService apiService;
    private AttendanceAdapter adapter;
    private String selectedDate;
    private String selectedCategory = "All";

    private final SimpleDateFormat dateFormat = new SimpleDateFormat("yyyy-MM-dd", Locale.getDefault());
    private final SimpleDateFormat displayFormat = new SimpleDateFormat("dd MMM yyyy", Locale.getDefault());

    @Override
    public View onCreateView(@NonNull LayoutInflater inflater, ViewGroup container, Bundle savedInstanceState) {
        binding = FragmentAttendanceBinding.inflate(inflater, container, false);
        return binding.getRoot();
    }

    private List<Staff> currentStaffList = new ArrayList<>();

    @Override
    public void onViewCreated(@NonNull View view, @Nullable Bundle savedInstanceState) {
        super.onViewCreated(view, savedInstanceState);

        // Set today as default date
        Calendar today = Calendar.getInstance();
        selectedDate = dateFormat.format(today.getTime());
        binding.tvSelectedDate.setText(displayFormat.format(today.getTime()));

        apiService = ApiClient.getClient(requireContext()).create(ApiService.class);

        adapter = new AttendanceAdapter();
        binding.recyclerView.setLayoutManager(new LinearLayoutManager(requireContext()));
        binding.recyclerView.setAdapter(adapter);

        adapter.setOnItemClickListener(this::showCheckOutDialog);

        binding.swipeRefresh.setOnRefreshListener(this::fetchAttendance);

        // Date picker
        binding.btnPickDate.setOnClickListener(v -> showDatePicker());

        // Category tabs
        binding.tabAll.setOnClickListener(v -> updateCategoryTab("All", binding.tabAll));
        binding.tabSecurity.setOnClickListener(v -> updateCategoryTab("Security", binding.tabSecurity));
        binding.tabHousekeeping.setOnClickListener(v -> updateCategoryTab("Housekeeping", binding.tabHousekeeping));
        binding.tabMaintenance.setOnClickListener(v -> updateCategoryTab("Maintenance", binding.tabMaintenance));

        binding.btnMarkAttendance.setOnClickListener(v -> showMarkAttendanceDialog());
        binding.btnDownloadLog.setOnClickListener(v -> downloadLog());

        fetchAttendance();
    }

    private void showDatePicker() {
        Calendar cal = Calendar.getInstance();
        DatePickerDialog dialog = new DatePickerDialog(requireContext(),
                (view, year, month, dayOfMonth) -> {
                    Calendar picked = Calendar.getInstance();
                    picked.set(year, month, dayOfMonth);
                    selectedDate = dateFormat.format(picked.getTime());
                    binding.tvSelectedDate.setText(displayFormat.format(picked.getTime()));
                    fetchAttendance();
                },
                cal.get(Calendar.YEAR),
                cal.get(Calendar.MONTH),
                cal.get(Calendar.DAY_OF_MONTH));
        dialog.show();
    }

    private void updateCategoryTab(String category, View selectedTab) {
        // Reset all tabs
        binding.tabAll.setBackgroundResource(R.drawable.rounded_card);
        binding.tabSecurity.setBackgroundResource(R.drawable.rounded_card);
        binding.tabHousekeeping.setBackgroundResource(R.drawable.rounded_card);
        binding.tabMaintenance.setBackgroundResource(R.drawable.rounded_card);

        binding.tabAll.setTextColor(getResources().getColor(R.color.text_muted, null));
        binding.tabSecurity.setTextColor(getResources().getColor(R.color.text_muted, null));
        binding.tabHousekeeping.setTextColor(getResources().getColor(R.color.text_muted, null));
        binding.tabMaintenance.setTextColor(getResources().getColor(R.color.text_muted, null));

        selectedTab.setBackgroundResource(R.drawable.rounded_input);
        ((TextView) selectedTab).setTextColor(getResources().getColor(R.color.primary, null));

        selectedCategory = category;
        fetchAttendance();
    }

    private void fetchAttendance() {
        binding.progressBar.setVisibility(View.VISIBLE);
        binding.tvEmpty.setVisibility(View.GONE);

        // Fetch staff by date from the backend
        apiService.getStaffByDate(selectedDate).enqueue(new Callback<List<Staff>>() {
            @Override
            public void onResponse(@NonNull Call<List<Staff>> call, @NonNull Response<List<Staff>> response) {
                binding.progressBar.setVisibility(View.GONE);
                binding.swipeRefresh.setRefreshing(false);

                if (response.isSuccessful() && response.body() != null) {
                    List<Staff> allStaff = response.body();
                    List<Staff> filtered = new ArrayList<>();

                    for (Staff s : allStaff) {
                        if (selectedCategory.equals("All") || selectedCategory.equals(s.getCategory())) {
                            filtered.add(s);
                        }
                    }

                    currentStaffList = filtered;
                    adapter.setStaffList(filtered);
                    updateSummaryStats(filtered);

                    if (filtered.isEmpty()) {
                        binding.tvEmpty.setVisibility(View.VISIBLE);
                        binding.tvEmpty.setText("No attendance records for " + binding.tvSelectedDate.getText());
                    }
                } else {
                    binding.tvEmpty.setVisibility(View.VISIBLE);
                    binding.tvEmpty.setText("Failed to load attendance data");
                    Toast.makeText(requireContext(), "Failed to load attendance", Toast.LENGTH_SHORT).show();
                }
            }

            @Override
            public void onFailure(@NonNull Call<List<Staff>> call, @NonNull Throwable t) {
                binding.progressBar.setVisibility(View.GONE);
                binding.swipeRefresh.setRefreshing(false);
                binding.tvEmpty.setVisibility(View.VISIBLE);
                binding.tvEmpty.setText("No connection to server");
                Toast.makeText(requireContext(), "Error: " + t.getMessage(), Toast.LENGTH_SHORT).show();
            }
        });
    }

    private void updateSummaryStats(List<Staff> staffList) {
        int onDuty = 0, offDuty = 0;
        for (Staff s : staffList) {
            if ("On Duty".equals(s.getStatus()))
                onDuty++;
            else
                offDuty++;
        }
        binding.tvOnDutyCount.setText(String.valueOf(onDuty));
        binding.tvOffDutyCount.setText(String.valueOf(offDuty));
        binding.tvTotalCount.setText(String.valueOf(staffList.size()));
    }

    private void showMarkAttendanceDialog() {
        binding.progressBar.setVisibility(View.VISIBLE);
        // Fetch all staff to populate Spinner
        apiService.getStaff().enqueue(new Callback<List<Staff>>() {
            @Override
            public void onResponse(@NonNull Call<List<Staff>> call, @NonNull Response<List<Staff>> response) {
                binding.progressBar.setVisibility(View.GONE);
                if (response.isSuccessful() && response.body() != null) {
                    List<Staff> allStaff = response.body();

                    // Filter out staff who already have attendance records for selectedDate
                    List<Staff> availableStaff = new ArrayList<>();
                    for (Staff s : allStaff) {
                        boolean alreadyMarked = false;
                        for (Staff record : currentStaffList) {
                            if (s.getName().equals(record.getName())) {
                                alreadyMarked = true;
                                break;
                            }
                        }
                        if (!alreadyMarked) {
                            availableStaff.add(s);
                        }
                    }

                    if (availableStaff.isEmpty()) {
                        Toast.makeText(requireContext(), "All staff have attendance records for today",
                                Toast.LENGTH_SHORT).show();
                        return;
                    }

                    showMarkDialog(availableStaff);
                } else {
                    Toast.makeText(requireContext(), "Failed to load staff directory", Toast.LENGTH_SHORT).show();
                }
            }

            @Override
            public void onFailure(@NonNull Call<List<Staff>> call, @NonNull Throwable t) {
                binding.progressBar.setVisibility(View.GONE);
                Toast.makeText(requireContext(), "Error: " + t.getMessage(), Toast.LENGTH_SHORT).show();
            }
        });
    }

    private void showMarkDialog(List<Staff> availableStaff) {
        android.app.AlertDialog.Builder builder = new android.app.AlertDialog.Builder(requireContext());
        View dialogView = getLayoutInflater().inflate(R.layout.dialog_mark_attendance, null);
        builder.setView(dialogView);
        android.app.AlertDialog dialog = builder.create();

        Spinner spStaff = dialogView.findViewById(R.id.spStaff);
        EditText etInTime = dialogView.findViewById(R.id.etInTime);
        EditText etPasscode = dialogView.findViewById(R.id.etPasscode);
        TextView btnCancel = dialogView.findViewById(R.id.btnCancel);
        TextView btnSubmit = dialogView.findViewById(R.id.btnSubmit);

        List<String> staffNames = new ArrayList<>();
        for (Staff s : availableStaff) {
            staffNames.add(s.getName() + " - " + s.getRole());
        }
        ArrayAdapter<String> spinAdapter = new ArrayAdapter<>(requireContext(), android.R.layout.simple_spinner_item,
                staffNames);
        spinAdapter.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item);
        spStaff.setAdapter(spinAdapter);

        // Default In Time to current time
        Calendar cal = Calendar.getInstance();
        SimpleDateFormat time24Format = new SimpleDateFormat("HH:mm", Locale.getDefault());
        etInTime.setText(time24Format.format(cal.getTime()));

        btnCancel.setOnClickListener(v -> dialog.dismiss());

        btnSubmit.setOnClickListener(v -> {
            int selectedPos = spStaff.getSelectedItemPosition();
            if (selectedPos < 0 || selectedPos >= availableStaff.size())
                return;

            Staff originalStaff = availableStaff.get(selectedPos);
            String inTimeRaw = etInTime.getText().toString().trim();
            String passcode = etPasscode.getText().toString().trim();

            if (inTimeRaw.isEmpty()) {
                Toast.makeText(requireContext(), "In Time is required", Toast.LENGTH_SHORT).show();
                return;
            }

            if (passcode.isEmpty()) {
                Toast.makeText(requireContext(), "Passcode is required", Toast.LENGTH_SHORT).show();
                return;
            }

            if (!passcode.equals(originalStaff.getPasscode())) {
                Toast.makeText(requireContext(), "Incorrect passcode", Toast.LENGTH_SHORT).show();
                return;
            }

            // Create attendance record
            Staff record = new Staff();
            record.setEmpId(originalStaff.getEmpId());
            record.setName(originalStaff.getName());
            record.setRole(originalStaff.getRole());
            record.setCategory(originalStaff.getCategory());
            record.setContact(originalStaff.getContact());
            record.setAvatar(originalStaff.getAvatar());
            record.setDate(selectedDate);
            record.setInTime(formatTime12Hr(inTimeRaw));
            record.setOutTime("--");
            record.setDutyHours("0.0 hrs");
            record.setStatus("On Duty");

            binding.progressBar.setVisibility(View.VISIBLE);
            dialog.dismiss();

            apiService.createStaff(record).enqueue(new Callback<Staff>() {
                @Override
                public void onResponse(@NonNull Call<Staff> call, @NonNull Response<Staff> response) {
                    binding.progressBar.setVisibility(View.GONE);
                    if (response.isSuccessful()) {
                        Toast.makeText(requireContext(), "Attendance marked successfully", Toast.LENGTH_SHORT).show();
                        fetchAttendance();
                    } else {
                        Toast.makeText(requireContext(), "Failed to mark attendance", Toast.LENGTH_SHORT).show();
                    }
                }

                @Override
                public void onFailure(@NonNull Call<Staff> call, @NonNull Throwable t) {
                    binding.progressBar.setVisibility(View.GONE);
                    Toast.makeText(requireContext(), "Error: " + t.getMessage(), Toast.LENGTH_SHORT).show();
                }
            });
        });

        dialog.show();
    }

    private void showCheckOutDialog(Staff staff) {
        if (!"On Duty".equals(staff.getStatus())) {
            Toast.makeText(requireContext(), "Staff is already Off Duty", Toast.LENGTH_SHORT).show();
            return;
        }

        android.app.AlertDialog.Builder builder = new android.app.AlertDialog.Builder(requireContext());
        builder.setTitle("Check Out Staff");
        builder.setMessage("Are you sure you want to check out " + staff.getName() + "?");

        final EditText input = new EditText(requireContext());
        input.setHint("Out Time (HH:MM)");
        Calendar cal = Calendar.getInstance();
        SimpleDateFormat time24Format = new SimpleDateFormat("HH:mm", Locale.getDefault());
        input.setText(time24Format.format(cal.getTime()));
        input.setPadding(32, 16, 32, 16);
        builder.setView(input);

        builder.setPositiveButton("Check Out", (dialog, which) -> {
            String outTimeRaw = input.getText().toString().trim();
            if (outTimeRaw.isEmpty()) {
                Toast.makeText(requireContext(), "Out Time is required", Toast.LENGTH_SHORT).show();
                return;
            }

            String inTime12 = staff.getInTime();
            String outTime12 = formatTime12Hr(outTimeRaw);

            staff.setOutTime(outTime12);
            staff.setStatus("Off Duty");
            staff.setDutyHours(calculateDutyHours(inTime12, outTime12));

            binding.progressBar.setVisibility(View.VISIBLE);
            apiService.updateStaff(staff.getId(), staff).enqueue(new Callback<Staff>() {
                @Override
                public void onResponse(@NonNull Call<Staff> call, @NonNull Response<Staff> response) {
                    binding.progressBar.setVisibility(View.GONE);
                    if (response.isSuccessful()) {
                        Toast.makeText(requireContext(), "Checked out successfully", Toast.LENGTH_SHORT).show();
                        fetchAttendance();
                    } else {
                        Toast.makeText(requireContext(), "Failed to check out", Toast.LENGTH_SHORT).show();
                    }
                }

                @Override
                public void onFailure(@NonNull Call<Staff> call, @NonNull Throwable t) {
                    binding.progressBar.setVisibility(View.GONE);
                    Toast.makeText(requireContext(), "Error: " + t.getMessage(), Toast.LENGTH_SHORT).show();
                }
            });
        });

        builder.setNegativeButton("Cancel", (dialog, which) -> dialog.cancel());
        builder.show();
    }

    private String formatTime12Hr(String time24) {
        try {
            SimpleDateFormat format24 = new SimpleDateFormat("HH:mm", Locale.US);
            SimpleDateFormat format12 = new SimpleDateFormat("hh:mm a", Locale.US);
            java.util.Date date = format24.parse(time24);
            if (date != null) {
                return format12.format(date);
            }
        } catch (Exception e) {
            e.printStackTrace();
        }
        return time24;
    }

    private String calculateDutyHours(String inTimeStr, String outTimeStr) {
        try {
            SimpleDateFormat timeFormat = new SimpleDateFormat("hh:mm a", Locale.US);
            java.util.Date inTime = timeFormat.parse(inTimeStr);
            java.util.Date outTime = timeFormat.parse(outTimeStr);
            if (inTime != null && outTime != null) {
                long diff = outTime.getTime() - inTime.getTime();
                if (diff < 0) {
                    diff += 24 * 60 * 60 * 1000;
                }
                double hours = (double) diff / (1000 * 60 * 60);
                return String.format(Locale.US, "%.1f hrs", hours);
            }
        } catch (Exception e) {
            e.printStackTrace();
        }
        return "0.0 hrs";
    }

    private void downloadLog() {
        if (currentStaffList == null || currentStaffList.isEmpty()) {
            Toast.makeText(requireContext(), "No logs to export", Toast.LENGTH_SHORT).show();
            return;
        }

        StringBuilder csv = new StringBuilder();
        csv.append("Employee ID,Name,Role,Category,Contact,Status,In Time,Out Time,Duty Hours,Date\n");
        for (Staff s : currentStaffList) {
            csv.append(s.getEmpId()).append(",")
                    .append(s.getName()).append(",")
                    .append(s.getRole()).append(",")
                    .append(s.getCategory()).append(",")
                    .append(s.getContact()).append(",")
                    .append(s.getStatus()).append(",")
                    .append(s.getInTime()).append(",")
                    .append(s.getOutTime()).append(",")
                    .append(s.getDutyHours()).append(",")
                    .append(s.getDate()).append("\n");
        }

        try {
            File cachePath = new File(requireContext().getCacheDir(), "csv");
            cachePath.mkdirs();
            File newFile = new File(cachePath, "attendance_log_" + selectedDate + ".csv");
            java.io.FileWriter writer = new java.io.FileWriter(newFile);
            writer.write(csv.toString());
            writer.close();

            android.net.Uri contentUri = androidx.core.content.FileProvider.getUriForFile(
                    requireContext(),
                    requireContext().getPackageName() + ".fileprovider",
                    newFile);

            if (contentUri != null) {
                Intent shareIntent = new Intent();
                shareIntent.setAction(Intent.ACTION_SEND);
                shareIntent.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
                shareIntent.setDataAndType(contentUri, requireContext().getContentResolver().getType(contentUri));
                shareIntent.putExtra(Intent.EXTRA_STREAM, contentUri);
                shareIntent.setType("text/csv");
                startActivity(Intent.createChooser(shareIntent, "Export Attendance Log"));
            }
        } catch (Exception e) {
            Toast.makeText(requireContext(), "Failed to export log: " + e.getMessage(), Toast.LENGTH_SHORT).show();
        }
    }

    @Override
    public void onDestroyView() {
        super.onDestroyView();
        binding = null;
    }
}
