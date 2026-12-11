package com.example.smartappartment;

import android.app.AlertDialog;
import android.os.Bundle;
import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.widget.ArrayAdapter;
import android.widget.Button;
import android.widget.EditText;
import android.widget.ImageView;
import android.widget.Spinner;
import android.widget.TextView;
import android.widget.Toast;

import androidx.annotation.NonNull;
import androidx.appcompat.app.AppCompatActivity;
import androidx.recyclerview.widget.GridLayoutManager;
import androidx.recyclerview.widget.RecyclerView;

import com.example.smartappartment.api.ApiClient;
import com.example.smartappartment.api.ApiService;
import com.example.smartappartment.databinding.ActivityBlockDetailsBinding;
import com.example.smartappartment.models.House;

import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

import retrofit2.Call;
import retrofit2.Callback;
import retrofit2.Response;

public class BlockDetailsActivity extends AppCompatActivity {

    private ActivityBlockDetailsBinding binding;
    private ApiService apiService;
    private HouseAdapter adapter;
    private String blockId;
    private String blockName;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        binding = ActivityBlockDetailsBinding.inflate(getLayoutInflater());
        setContentView(binding.getRoot());

        blockId = getIntent().getStringExtra("block_id");
        blockName = getIntent().getStringExtra("block_name");

        if (blockId == null) {
            Toast.makeText(this, "Invalid Block", Toast.LENGTH_SHORT).show();
            finish();
            return;
        }

        binding.tvBlockTitle.setText(blockName != null ? blockName : blockId);
        binding.btnBack.setOnClickListener(v -> finish());

        apiService = ApiClient.getClient(this).create(ApiService.class);

        adapter = new HouseAdapter();
        GridLayoutManager layoutManager = new GridLayoutManager(this, 3);
        layoutManager.setSpanSizeLookup(new GridLayoutManager.SpanSizeLookup() {
            @Override
            public int getSpanSize(int position) {
                return adapter.getItemViewType(position) == DisplayItem.TYPE_HEADER ? 3 : 1;
            }
        });
        binding.recyclerView.setLayoutManager(layoutManager);
        binding.recyclerView.setAdapter(adapter);

        binding.swipeRefresh.setOnRefreshListener(this::fetchHouses);

        fetchHouses();
    }

    private void fetchHouses() {
        binding.progressBar.setVisibility(View.VISIBLE);
        apiService.getBlockHouses(blockId).enqueue(new Callback<List<House>>() {
            @Override
            public void onResponse(@NonNull Call<List<House>> call, @NonNull Response<List<House>> response) {
                binding.progressBar.setVisibility(View.GONE);
                binding.swipeRefresh.setRefreshing(false);
                if (response.isSuccessful() && response.body() != null) {
                    setupRecyclerViewData(response.body());
                } else {
                    Toast.makeText(BlockDetailsActivity.this, "Failed to load houses", Toast.LENGTH_SHORT).show();
                }
            }

            @Override
            public void onFailure(@NonNull Call<List<House>> call, @NonNull Throwable t) {
                binding.progressBar.setVisibility(View.GONE);
                binding.swipeRefresh.setRefreshing(false);
                Toast.makeText(BlockDetailsActivity.this, "Error: " + t.getMessage(), Toast.LENGTH_SHORT).show();
            }
        });
    }

    private void setupRecyclerViewData(List<House> houses) {
        // Group by floor
        Map<String, List<House>> grouped = new HashMap<>();
        for (House h : houses) {
            String floor = h.getFloor() != null ? h.getFloor() : "Floor 1";
            if (!grouped.containsKey(floor)) {
                grouped.put(floor, new ArrayList<>());
            }
            grouped.get(floor).add(h);
        }

        // Sort floors numerically
        List<String> sortedFloors = new ArrayList<>(grouped.keySet());
        Collections.sort(sortedFloors, (f1, f2) -> {
            int n1 = getFloorNum(f1);
            int n2 = getFloorNum(f2);
            return Integer.compare(n1, n2);
        });

        // Build flat list for adapter
        List<DisplayItem> items = new ArrayList<>();
        for (String floor : sortedFloors) {
            items.add(new DisplayItem(floor));
            List<House> floorHouses = grouped.get(floor);
            // Sort houses numerically by ID
            Collections.sort(floorHouses, (h1, h2) -> {
                try {
                    return Integer.compare(Integer.parseInt(h1.getId()), Integer.parseInt(h2.getId()));
                } catch (Exception e) {
                    return h1.getId().compareTo(h2.getId());
                }
            });
            for (House h : floorHouses) {
                items.add(new DisplayItem(h));
            }
        }

        adapter.setItems(items);
    }

    private int getFloorNum(String floorName) {
        try {
            return Integer.parseInt(floorName.replaceAll("[^0-9]", ""));
        } catch (Exception e) {
            return 0;
        }
    }

    private void showHouseDetailsDialog(House house) {
        AlertDialog.Builder builder = new AlertDialog.Builder(this);
        View dialogView = getLayoutInflater().inflate(R.layout.dialog_house_details, null);
        builder.setView(dialogView);
        AlertDialog dialog = builder.create();

        TextView tvTitle = dialogView.findViewById(R.id.tvTitle);
        EditText etOwner = dialogView.findViewById(R.id.etOwner);
        EditText etEmail = dialogView.findViewById(R.id.etEmail);
        EditText etPhone = dialogView.findViewById(R.id.etPhone);
        Spinner spType = dialogView.findViewById(R.id.spType);
        Button btnCancel = dialogView.findViewById(R.id.btnCancel);
        Button btnAction = dialogView.findViewById(R.id.btnAction);

        tvTitle.setText("Place Details - " + house.getId());
        etOwner.setText(house.getOwner());
        etEmail.setText(house.getEmail() != null ? house.getEmail() : "owner" + house.getId() + "@example.com");
        etPhone.setText(house.getPhone() != null ? house.getPhone() : "+91 9876543210");

        String[] types = { "Family", "Bachelor" };
        ArrayAdapter<String> spinAdapter = new ArrayAdapter<>(this, android.R.layout.simple_spinner_item, types);
        spinAdapter.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item);
        spType.setAdapter(spinAdapter);

        if ("Bachelor".equals(house.getType())) {
            spType.setSelection(1);
        } else {
            spType.setSelection(0);
        }

        final boolean[] isEditMode = { false };

        btnCancel.setOnClickListener(v -> dialog.dismiss());

        btnAction.setOnClickListener(v -> {
            if (!isEditMode[0]) {
                // Switch to edit mode
                isEditMode[0] = true;
                etOwner.setEnabled(true);
                etEmail.setEnabled(true);
                etPhone.setEnabled(true);
                spType.setEnabled(true);
                btnAction.setText("Save Changes");
            } else {
                // Save changes
                String owner = etOwner.getText().toString().trim();
                String email = etEmail.getText().toString().trim();
                String phone = etPhone.getText().toString().trim();
                String type = spType.getSelectedItem().toString();

                if (owner.isEmpty()) {
                    Toast.makeText(BlockDetailsActivity.this, "Owner name is required", Toast.LENGTH_SHORT).show();
                    return;
                }

                house.setOwner(owner);
                house.setEmail(email);
                house.setPhone(phone);
                house.setType(type);
                house.setBlockId(blockId); // Ensure block_id is set for composite key lookup

                btnAction.setEnabled(false);
                apiService.updateHouse(house.getId(), house).enqueue(new Callback<House>() {
                    @Override
                    public void onResponse(@NonNull Call<House> call, @NonNull Response<House> response) {
                        dialog.dismiss();
                        if (response.isSuccessful()) {
                            Toast.makeText(BlockDetailsActivity.this, "House details updated successfully",
                                    Toast.LENGTH_SHORT).show();
                            fetchHouses();
                        } else {
                            Toast.makeText(BlockDetailsActivity.this, "Failed to update house details",
                                    Toast.LENGTH_SHORT).show();
                        }
                    }

                    @Override
                    public void onFailure(@NonNull Call<House> call, @NonNull Throwable t) {
                        dialog.dismiss();
                        Toast.makeText(BlockDetailsActivity.this, "Error: " + t.getMessage(), Toast.LENGTH_SHORT)
                                .show();
                    }
                });
            }
        });

        dialog.show();
    }

    // Display Item wrapper
    static class DisplayItem {
        static final int TYPE_HEADER = 0;
        static final int TYPE_HOUSE = 1;

        int type;
        String floorName;
        House house;

        DisplayItem(String floorName) {
            this.type = TYPE_HEADER;
            this.floorName = floorName;
        }

        DisplayItem(House house) {
            this.type = TYPE_HOUSE;
            this.house = house;
        }
    }

    // RecyclerView Adapter
    class HouseAdapter extends RecyclerView.Adapter<RecyclerView.ViewHolder> {

        private List<DisplayItem> items = new ArrayList<>();

        public void setItems(List<DisplayItem> items) {
            this.items = items;
            notifyDataSetChanged();
        }

        @Override
        public int getItemViewType(int position) {
            return items.get(position).type;
        }

        @NonNull
        @Override
        public RecyclerView.ViewHolder onCreateViewHolder(@NonNull ViewGroup parent, int viewType) {
            if (viewType == DisplayItem.TYPE_HEADER) {
                View view = LayoutInflater.from(parent.getContext()).inflate(R.layout.item_floor_header, parent, false);
                return new HeaderViewHolder(view);
            } else {
                View view = LayoutInflater.from(parent.getContext()).inflate(R.layout.item_house, parent, false);
                return new HouseViewHolder(view);
            }
        }

        @Override
        public void onBindViewHolder(@NonNull RecyclerView.ViewHolder holder, int position) {
            DisplayItem item = items.get(position);
            if (getItemViewType(position) == DisplayItem.TYPE_HEADER) {
                HeaderViewHolder hHolder = (HeaderViewHolder) holder;
                hHolder.tvFloorName.setText(item.floorName);
            } else {
                HouseViewHolder hHolder = (HouseViewHolder) holder;
                House house = item.house;
                hHolder.tvHouseId.setText(house.getId());
                hHolder.tvOwner.setText(house.getOwner());
                hHolder.tvType.setText(house.getType());

                boolean hasDues = house.getDues() > 0;
                if (hasDues) {
                    hHolder.ivStatusIcon.setImageResource(android.R.drawable.presence_busy);
                    hHolder.ivStatusIcon.setColorFilter(getResources().getColor(R.color.danger));
                } else {
                    hHolder.ivStatusIcon.setImageResource(android.R.drawable.presence_online);
                    hHolder.ivStatusIcon.setColorFilter(getResources().getColor(R.color.success));
                }

                hHolder.itemView.setOnClickListener(v -> showHouseDetailsDialog(house));
            }
        }

        @Override
        public int getItemCount() {
            return items.size();
        }

        class HeaderViewHolder extends RecyclerView.ViewHolder {
            TextView tvFloorName;

            HeaderViewHolder(View itemView) {
                super(itemView);
                tvFloorName = (TextView) itemView;
            }
        }

        class HouseViewHolder extends RecyclerView.ViewHolder {
            TextView tvHouseId;
            TextView tvOwner;
            TextView tvType;
            ImageView ivStatusIcon;

            HouseViewHolder(View itemView) {
                super(itemView);
                tvHouseId = itemView.findViewById(R.id.tvHouseId);
                tvOwner = itemView.findViewById(R.id.tvOwner);
                tvType = itemView.findViewById(R.id.tvType);
                ivStatusIcon = itemView.findViewById(R.id.ivStatusIcon);
            }
        }
    }
}
