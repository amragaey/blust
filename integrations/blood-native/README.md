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

Not tested: a phone, a simulator or Expo, and `blood-native new` followed by these steps.

On a phone, `127.0.0.1` is the phone itself. The app needs your computer's network address, and the
API must use `listen_all` instead of `listen`. Do that only on a network you trust: the API has no
login.
