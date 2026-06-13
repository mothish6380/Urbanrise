package com.example.smartappartment.utils;

import android.content.Context;
import android.content.SharedPreferences;

public class SessionManager {
    private SharedPreferences prefs;
    private SharedPreferences.Editor editor;

    public SessionManager(Context context) {
        prefs = context.getSharedPreferences(Constants.PREF_NAME, Context.MODE_PRIVATE);
        editor = prefs.edit();
    }

    public void saveAuthToken(String token) {
        editor.putString(Constants.KEY_TOKEN, token);
        editor.apply();
    }

    public String getAuthToken() {
        return prefs.getString(Constants.KEY_TOKEN, null);
    }

    public void saveUserDetails(String role, String username, String fullname, String phone) {
        editor.putString(Constants.KEY_ROLE, role);
        editor.putString(Constants.KEY_USERNAME, username);
        editor.putString(Constants.KEY_FULLNAME, fullname);
        editor.putString(Constants.KEY_PHONE, phone);
        editor.apply();
    }
    
    public void updateProfileDetails(String fullname, String phone) {
        editor.putString(Constants.KEY_FULLNAME, fullname);
        editor.putString(Constants.KEY_PHONE, phone);
        editor.apply();
    }

    public String getRole() {
        return prefs.getString(Constants.KEY_ROLE, "admin");
    }

    public String getUsername() {
        return prefs.getString(Constants.KEY_USERNAME, "");
    }
    
    public String getFullname() {
        return prefs.getString(Constants.KEY_FULLNAME, getUsername());
    }
    
    public String getPhone() {
        return prefs.getString(Constants.KEY_PHONE, "");
    }

    public boolean isLoggedIn() {
        return getAuthToken() != null && !getAuthToken().isEmpty();
    }

    public void logout() {
        editor.clear();
        editor.apply();
    }
}
