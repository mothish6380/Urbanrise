package com.example.smartappartment.adapters;

import android.view.LayoutInflater;
import android.view.ViewGroup;

import androidx.annotation.NonNull;
import androidx.recyclerview.widget.RecyclerView;

import com.example.smartappartment.databinding.ItemGuestPassBinding;
import com.example.smartappartment.models.GuestPass;

import java.util.ArrayList;
import java.util.List;

public class GuestPassAdapter extends RecyclerView.Adapter<GuestPassAdapter.GuestPassViewHolder> {

    private List<GuestPass> guestList = new ArrayList<>();

    public void setGuestPasses(List<GuestPass> guests) {
        this.guestList = guests;
        notifyDataSetChanged();
    }

    @NonNull
    @Override
    public GuestPassViewHolder onCreateViewHolder(@NonNull ViewGroup parent, int viewType) {
        ItemGuestPassBinding binding = ItemGuestPassBinding.inflate(LayoutInflater.from(parent.getContext()), parent, false);
        return new GuestPassViewHolder(binding);
    }

    @Override
    public void onBindViewHolder(@NonNull GuestPassViewHolder holder, int position) {
        GuestPass guest = guestList.get(position);
        holder.binding.tvName.setText(guest.getGuest());
        holder.binding.tvDetails.setText("Unit: " + guest.getUnit() + " • " + guest.getEntryTime());
        holder.binding.tvStatus.setText(guest.getStatus());
        holder.binding.tvCode.setText(guest.getCode() != null ? "#" + guest.getCode() : "#---");
    }

    @Override
    public int getItemCount() {
        return guestList.size();
    }

    static class GuestPassViewHolder extends RecyclerView.ViewHolder {
        ItemGuestPassBinding binding;

        GuestPassViewHolder(ItemGuestPassBinding binding) {
            super(binding.getRoot());
            this.binding = binding;
        }
    }
}
