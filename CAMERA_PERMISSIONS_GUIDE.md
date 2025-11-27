# Camera Permissions Guide - QR Scanner Fix

## 📷 Problem: "QR Scanner failed to start. Camera access denied or not available."

This happens when your browser doesn't have permission to access your phone's camera.

---

## ✅ Quick Fix

### Step 1: Allow Camera Permission

When you tap the QR Scanner button, your browser will ask for camera permission:
- **Tap "Allow"** or **"OK"**

If you accidentally tapped "Block" or "Deny", follow the steps below.

---

## 🔧 How to Enable Camera Permissions

### Android Chrome

1. **Tap the lock icon** (🔒) or info icon (ℹ️) in the address bar
2. Tap **"Permissions"** or **"Site settings"**
3. Find **"Camera"**
4. Change to **"Allow"**
5. **Refresh the page** (pull down or tap refresh button)
6. Try QR scanner again

**Alternative Method:**
1. Tap the **three dots menu** (⋮) in top-right
2. Tap **"Settings"**
3. Tap **"Site settings"**
4. Tap **"Camera"**
5. Find your site (e.g., `192.168.1.201:5001`)
6. Change to **"Allow"**
7. Go back and refresh the page

---

### Android Firefox

1. **Tap the lock icon** (🔒) in the address bar
2. Tap **"Edit Site Settings"**
3. Find **"Camera"**
4. Change to **"Allowed"**
5. **Refresh the page**
6. Try QR scanner again

---

### iPhone/iPad Safari

1. Go to **Settings** app on your iPhone
2. Scroll down and tap **"Safari"**
3. Scroll down to **"Settings for Websites"**
4. Tap **"Camera"**
5. Change to **"Allow"** or **"Ask"**
6. Go back to Safari and **refresh the page**
7. When prompted, tap **"Allow"**

**In-Browser Method:**
1. Tap **"aA"** icon in the address bar
2. Tap **"Website Settings"**
3. Find **"Camera"**
4. Change to **"Allow"**
5. Refresh the page

---

### Samsung Internet

1. **Tap the lock icon** in the address bar
2. Tap **"Permissions"**
3. Find **"Camera"**
4. Change to **"Allow"**
5. **Refresh the page**
6. Try QR scanner again

---

### Microsoft Edge Mobile

1. **Tap the three dots** (...) menu
2. Tap **"Settings"**
3. Tap **"Site permissions"**
4. Tap **"Camera"**
5. Find your site
6. Change to **"Allow"**
7. Go back and refresh the page

---

## 🔍 Troubleshooting

### Still Not Working?

**1. Check if Camera is Working**
- Open your phone's Camera app
- Take a test photo
- If camera doesn't work, restart your phone

**2. Clear Browser Cache**
- Go to browser settings
- Clear cache and cookies
- Refresh the page
- Try again

**3. Try Different Browser**
- Chrome (recommended)
- Firefox
- Samsung Internet
- Microsoft Edge

**4. Check HTTPS Connection**
- Make sure you're using `https://` not `http://`
- Camera access requires HTTPS on mobile devices
- Your URL should look like: `https://192.168.1.201:5001`

**5. Restart Browser**
- Close the browser completely
- Clear it from recent apps
- Open browser again
- Navigate to the site

**6. Restart Phone**
- Sometimes a simple restart fixes permission issues
- Turn off phone
- Turn on phone
- Try again

---

## ⚠️ Common Issues

### "Camera is being used by another app"
- Close all other apps that might use the camera
- Close Facebook, Instagram, Snapchat, etc.
- Try the QR scanner again

### "No camera found on this device"
- Your device might not have a camera
- Camera might be disabled in phone settings
- Check if camera works in other apps

### "Connection is not secure"
- You need to accept the HTTPS security warning first
- Tap "Advanced" → "Proceed to site"
- Then try camera permissions

---

## 📱 Browser Compatibility

| Browser | Android | iOS | Notes |
|---------|---------|-----|-------|
| Chrome | ✅ | ✅ | Best support |
| Safari | N/A | ✅ | iOS default |
| Firefox | ✅ | ✅ | Good support |
| Samsung Internet | ✅ | N/A | Samsung devices |
| Edge | ✅ | ✅ | Good support |

---

## 🎯 Step-by-Step Visual Guide

### When You See the Permission Prompt:

```
┌─────────────────────────────────────┐
│  https://192.168.1.201:5001         │
│  wants to use your camera           │
│                                     │
│  [Block]           [Allow]          │
└─────────────────────────────────────┘
```

**Always tap "Allow"!**

---

### If You See the Error Message:

```
┌─────────────────────────────────────┐
│  QR Scanner failed to start.        │
│                                     │
│  📷 Camera Permission Denied        │
│                                     │
│  To fix this:                       │
│  1. Tap the lock icon in address bar│
│  2. Find "Camera" permissions       │
│  3. Change to "Allow"               │
│  4. Refresh the page and try again  │
│                                     │
│  [OK]                               │
└─────────────────────────────────────┘
```

**Follow the instructions in the message!**

---

## ✅ Success Indicators

You'll know it's working when:
- ✓ Camera preview appears in the scanner window
- ✓ Green scanning box is visible
- ✓ Camera is actively looking for QR codes
- ✓ No error messages appear

---

## 💡 Tips

### First Time Setup
1. Always tap "Allow" when asked for camera permission
2. Some browsers ask every time, some remember your choice
3. HTTPS is required for camera access on mobile

### Best Practices
- Use Chrome or Safari for best compatibility
- Keep your browser updated
- Grant camera permission when prompted
- Use rear camera (environment) for better scanning

### Privacy Note
- Camera permission is only used for QR scanning
- No photos or videos are saved
- Camera access stops when you close the scanner
- You can revoke permission anytime in browser settings

---

## 🆘 Still Having Issues?

If camera permissions still don't work:

1. **Check your phone's settings:**
   - Settings → Apps → [Your Browser] → Permissions → Camera → Allow

2. **Update your browser:**
   - Go to Play Store/App Store
   - Update to latest version

3. **Use manual input instead:**
   - Most features have a "Manual Input" option
   - You can type information instead of scanning

4. **Contact support:**
   - Take a screenshot of the error
   - Note your phone model and browser
   - Report the issue

---

## 📋 Quick Checklist

Before trying QR scanner:
- [ ] Using HTTPS (not HTTP)
- [ ] Accepted security certificate warning
- [ ] Browser has camera permission
- [ ] Camera works in other apps
- [ ] No other apps using camera
- [ ] Browser is up to date

---

**✅ After following this guide, your QR scanner should work perfectly!**

For more help, see: `MOBILE_ACCESS_GUIDE.md`
