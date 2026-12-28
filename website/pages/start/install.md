---
title: Install
sidebar:
  order: 1
---

You need [Blood v0.0.25](https://github.com/anomalyco/blood/releases/tag/v0.0.25). Blood has no central
registry: packages are fetched from git tags.

## Start from the template

```sh
git clone --depth 1 https://github.com/amragaey/blust && cp -r blust/template my-app
cd my-app
blood pkg lock && blood test && blood run
```

The server listens on port 3000; set `PORT` to change it.

## Add to an existing package

{{section:README.md#Add it to your app}}
