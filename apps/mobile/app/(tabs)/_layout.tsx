import { Tabs } from 'expo-router';
import React from 'react';

export default function TabsLayout() {
  return (
    <Tabs>
      <Tabs.Screen
        name="home"
        options={{
          title: '首页',
        }}
      />
      <Tabs.Screen
        name="learn"
        options={{
          title: '学习',
        }}
      />
      <Tabs.Screen
        name="profile"
        options={{
          title: '我的',
        }}
      />
      <Tabs.Screen
        name="settings"
        options={{
          title: '设置',
        }}
      />
    </Tabs>
  );
}