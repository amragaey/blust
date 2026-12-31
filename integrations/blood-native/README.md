# Blust with Blood Native

A notes app for phones, written with [Blood Native](https://github.com/erkamyaman/blood-native),
whose notes live in a Blust API. Both sides are Blood. Blood Native is an independent project and is
not affiliated with Blust.

![Typing a note on the phone screen and adding it](media/notes.gif)

## The API

[`examples/notes`](../../examples/notes) lists, shows and creates notes. It listens on
`127.0.0.1:3000`, and its CORS guard allows only the browser preview's origin.

```sh
git clone https://github.com/amragaey/blust && cd blust/examples/notes
blood run            # Blood 0.0.27
```

## The app

Make a Blood Native app (see their README), then replace its `src/main.blood` and
`src/main_tests.blood` with the two files in [`app/src`](app/src):

```sh
npx blood-native test
npx blood-native web      # http://localhost:4800
```

The app sends requests with `v.fetch`. In its tests, `t.reply` stands in for the API.

## What was tested

In the browser preview on macOS, on 2026-12-29:

- Blood Native `main` at `f3a1ba4` with Blood 0.0.25: tests, web build, loading and adding notes.
- The published `blood-native` 0.2.2 with Blood 0.0.23: the same.

On an Android phone (Galaxy A55, Android 14) in Expo Go, on 2026-12-31, with the published
`blood-native` 0.2.2: loading and adding notes, over USB and over Wi-Fi.

Not tested: iOS, an emulator, a release build, and `blood-native new` followed by these steps.

On a phone, `127.0.0.1` is the phone itself. Either:

- over USB, run `adb reverse tcp:3000 tcp:3000` and change nothing, or
- over Wi-Fi, put your computer's network address in `API` at the top of the app's
  `src/main.blood`, and use `listen_all` instead of `listen` in the API. Do that only on a network
  you trust: the API has no login.
