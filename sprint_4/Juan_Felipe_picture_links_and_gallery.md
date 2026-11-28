# Picture links and gallery photos in Kotlin (Sprint 4 additional feature)

Reworked how product and wishlist pictures are added in the Android app. Pasting a link was the only way to attach a picture and it often failed: on Android many images only offer "Copy image", which does not give a link, and many store pages do not expose their picture to a plain request.

## What the user sees

- A **Picture link** field with a **Paste** button, and a short notice when an image was copied instead of a link.
- A preview while typing.
- A **Choose from gallery** option that uploads a photo from the phone.
- If no picture can be obtained, the product is saved anyway, with a card without image and no error.

## How a link becomes a picture

When a link is saved, it is resolved in this order: [`ImageLinkResolver`](https://github.com/Moviles-G13-S1/whynot-front-kotlin/blob/main/app/src/main/java/com/example/whynotkotlin/model/repositories/ImageLinkResolver.kt)

1. If the link is already an image, it is used directly (`http` is turned into `https`).
2. If it is a product page, the image the page declares for sharing (`og:image`) is used.
3. For Amazon, the product code (ASIN) in the link is used to ask Amazon's image server; an image of one pixel, returned for an unknown code, is discarded. Short share links (`a.co`, `amzn.to`) are followed to the product first.
4. If everything else fails, `PagePictureFinder` opens the page in an invisible browser and takes the main image: the share image, then the product image in the page's structured data (JSON-LD), then the largest image visible. It gives up after about 15 seconds and the product is saved with what was pasted.

The Store link can be used as the source when the Picture field is left empty.

## Gallery upload

"Choose from gallery" compresses the photo and uploads it to Firebase Storage (`productPhotos/{uid}` and `wishlistPhotos/{uid}`; owner only, JPEG up to 5 MB, rules in `storage.rules`). The download link is stored in the same image field as a pasted link, so the Flutter app displays it without any change.

## Related fix: store websites

"Store website" in a nearby store's detail opened the `websiteUrl` stored in Firestore for that store. The H&M link pointed to a page that no longer existed and was corrected to `https://co.hm.com/` (and in the stores seed, `scripts/seed-stores/index.mjs`).

## Verification

`PictureControllerTest` and `ImageLinksTest`; tested on a Samsung Galaxy A35 with Amazon and other store links, and with gallery photos.
