package com.example.smartappartment.adapters;

import android.view.LayoutInflater;
import android.view.ViewGroup;
import android.widget.ImageView;
import android.widget.TextView;
import android.widget.Button;

import androidx.annotation.NonNull;
import androidx.recyclerview.widget.RecyclerView;

import com.example.smartappartment.databinding.ItemStaffBinding;
import com.example.smartappartment.models.Staff;

import java.util.ArrayList;
import java.util.List;

public class StaffAdapter extends RecyclerView.Adapter<StaffAdapter.StaffViewHolder> {

    private List<Staff> staffList = new ArrayList<>();

    public void setStaffList(List<Staff> staffList) {
        this.staffList = staffList;
        notifyDataSetChanged();
    }

    @NonNull
    @Override
    public StaffViewHolder onCreateViewHolder(@NonNull ViewGroup parent, int viewType) {
        ItemStaffBinding binding = ItemStaffBinding.inflate(LayoutInflater.from(parent.getContext()), parent, false);
        return new StaffViewHolder(binding);
    }

    @Override
    public void onBindViewHolder(@NonNull StaffViewHolder holder, int position) {
        Staff staff = staffList.get(position);
        holder.binding.tvName.setText(staff.getName());
        holder.binding.tvEmpId.setText(staff.getEmpId() != null ? staff.getEmpId() : "EMP-" + staff.getId());
        holder.binding.tvRole.setText(staff.getRole());

        holder.binding.tvStatus.setText(staff.getStatus() != null ? staff.getStatus() : "Unknown");
        holder.binding.tvInTime.setText("In: " + (staff.getInTime() != null ? staff.getInTime() : "--"));
        holder.binding.tvOutTime.setText("Out: " + (staff.getOutTime() != null ? staff.getOutTime() : "--"));

        setAvatarImage(holder.binding.ivAvatar, staff.getAvatar());

        holder.binding.btnProfile.setOnClickListener(v -> {
            android.content.Context context = v.getContext();
            android.app.AlertDialog.Builder builder = new android.app.AlertDialog.Builder(context);
            android.view.View dialogView = android.view.LayoutInflater.from(context)
                    .inflate(com.example.smartappartment.R.layout.dialog_staff_details, null);
            builder.setView(dialogView);
            android.app.AlertDialog dialog = builder.create();

            ImageView ivAvatar = dialogView.findViewById(com.example.smartappartment.R.id.ivAvatar);
            TextView tvName = dialogView.findViewById(com.example.smartappartment.R.id.tvName);
            TextView tvRole = dialogView.findViewById(com.example.smartappartment.R.id.tvRole);
            TextView tvEmpId = dialogView.findViewById(com.example.smartappartment.R.id.tvEmpId);
            TextView tvPasscode = dialogView.findViewById(com.example.smartappartment.R.id.tvPasscode);
            TextView tvContact = dialogView.findViewById(com.example.smartappartment.R.id.tvContact);
            TextView tvStatus = dialogView.findViewById(com.example.smartappartment.R.id.tvStatus);
            TextView tvAgeGender = dialogView.findViewById(com.example.smartappartment.R.id.tvAgeGender);
            TextView tvAddress = dialogView.findViewById(com.example.smartappartment.R.id.tvAddress);
            android.widget.Button btnClose = dialogView.findViewById(com.example.smartappartment.R.id.btnClose);

            tvName.setText(staff.getName());
            tvRole.setText(staff.getRole());
            tvEmpId.setText(staff.getEmpId() != null ? staff.getEmpId() : "EMP-" + staff.getId());
            tvPasscode.setText(staff.getPasscode() != null ? staff.getPasscode() : "1234");
            tvContact.setText(staff.getContact() != null ? staff.getContact() : "--");
            tvStatus.setText(staff.getStatus() != null ? staff.getStatus() : "Off Duty");

            int age = (staff.getId() % 30) + 22;
            String gender = (staff.getName() != null && (staff.getName().contains("Amita")
                    || staff.getName().contains("Sunita") || staff.getName().contains("Devi"))) ? "Female" : "Male";
            char blockChar = (char) ('A' + (staff.getId() % 4));
            String address = "No " + ((staff.getId() % 100) + 1) + ", Urbanrise Staff Quarters, Block " + blockChar;

            tvAgeGender.setText(age + " / " + gender);
            tvAddress.setText(address);

            setAvatarImage(ivAvatar, staff.getAvatar());

            btnClose.setOnClickListener(v2 -> dialog.dismiss());
            dialog.show();
        });
    }

    private void setAvatarImage(android.widget.ImageView imageView, String avatar) {
        if (avatar != null && !avatar.isEmpty()) {
            if (avatar.startsWith("data:image")) {
                try {
                    String base64Image = avatar.split(",")[1];
                    byte[] decodedString = android.util.Base64.decode(base64Image, android.util.Base64.DEFAULT);
                    android.graphics.Bitmap decodedByte = android.graphics.BitmapFactory.decodeByteArray(decodedString,
                            0, decodedString.length);
                    imageView.setImageBitmap(decodedByte);
                    return;
                } catch (Exception e) {
                    e.printStackTrace();
                }
            }
        }
        imageView.setImageResource(android.R.drawable.sym_def_app_icon);
    }

    @Override
    public int getItemCount() {
        return staffList.size();
    }

    static class StaffViewHolder extends RecyclerView.ViewHolder {
        ItemStaffBinding binding;

        StaffViewHolder(ItemStaffBinding binding) {
            super(binding.getRoot());
            this.binding = binding;
        }
    }
}
