// frontend/src/components/Profile.tsx
import { useEffect, useState } from 'react';
import { UserProfile } from '../types';
import userService from '../services/userService';

const Profile = () => {
  const [profile, setProfile] = useState<UserProfile | null>(null);

  useEffect(() => {
    userService.getProfile().then((response) => {
      setProfile(response.data);
    });
  }, []);

  if (!profile) {
    return <div>Loading...</div>;
  }

  return (
    <div>
      <h1>{profile.username}</h1>
      <p>Email: {profile.email}</p>
      <p>Subscription: {profile.subscription_tier_display}</p>
      {/* Render other profile information here */}
    </div>
  );
};

export default Profile;
