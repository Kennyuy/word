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
        name="vocabulary"
        options={{
          title: '词库',
        }}
      />
      <Tabs.Screen
        name="profile"
        options={{
          title: '我的',
        }}
      />
    </Tabs>
  );
}