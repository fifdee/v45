import datetime

from etsy_uploader.models import EtsyPreviewImage


async def get_preset_defaults(preset_name):
    if preset_name == 'generic':
        return {
            'name': preset_name,
            'description': """High-quality digital art. Instant download. Printable. 
Perfect for home decor, wall art, and more.             
Upon purchase, you will receive a digital download containing high-resolution JPG / PNG files compatible with all major design software, including Adobe Photoshop, Illustrator, and more.             
Please note that this is a digital product; no physical items will be shipped.""",
            'keywords': 'digital image,printable,digital art,instant download',
            'price': 3.00,
            'taxonomy_id': '2078',
            'should_auto_renew': True,
            'when_made': f'2020_{datetime.datetime.now().year}',
            'publish_immediately': False,
        }
    elif 'custom' in preset_name:
        return {
            'name': preset_name,
            'description': """High-quality digital art. Instant download. Printable. 
Perfect for home decor, wall art, and more.             
Upon purchase, you will receive a digital download containing high-resolution JPG / PNG files compatible with all major design software, including Adobe Photoshop, Illustrator, and more.             
Please note that this is a digital product; no physical items will be shipped.""",
            'keywords': 'digital image,printable,digital art,instant download',
            'price': 3.00,
            'taxonomy_id': '2078',
            'should_auto_renew': True,
            'when_made': f'2020_{datetime.datetime.now().year}',
            'publish_immediately': False,
        }
    elif preset_name == 'digital_paper':
        return {
            'name': preset_name,
            'description': """High-quality digital paper - repeatable tiles (seamless pattern). Instant download. Printable. 
Perfect to wrap gifts for any occasion.             
Upon purchase, you will receive a digital download containing high-resolution PNG files compatible with all major design software, including Adobe Photoshop, Illustrator, and more.             
Please note that this is a digital product; no physical items will be shipped.""",
            'keywords': 'seamless pattern,digital paper,gift wrap,printable paper',
            'price': 3.00,
            'taxonomy_id': '6586',
            'should_auto_renew': True,
            'when_made': f'2020_{datetime.datetime.now().year}',
            'publish_immediately': False,
        }
    elif preset_name == 'wall_art':
        return {
            'name': preset_name,
            'description': """High-quality digital wall art. Instant download. Printable. Support for most common frame sizes. Perfect for home decor.
Upon purchase, you will receive a digital download containing high-resolution JPG / PNG files compatible with all major design software, including Adobe Photoshop, Illustrator, and more.
Please note that this is a digital product; no physical items will be shipped.""",
            'keywords': 'digital art,wall art,printable,instant download',
            'price': 3.00,
            'taxonomy_id': '2078',
            'should_auto_renew': True,
            'when_made': f'2020_{datetime.datetime.now().year}',
            'publish_immediately': False,
            'one_image_for_video': True,
        }
    elif preset_name == 'tumbler_wrap':
        return {
            'name': preset_name,
            'description': """High-quality tumbler wrap design. Instant download.
    Upon purchase, you will receive a digital download containing high-resolution JPG / PNG files compatible with all major design software, including Adobe Photoshop, Illustrator, and more.
    Please note that this is a digital product; no physical items will be shipped.""",
            'keywords': 'tumbler wrap,instant download,20 oz,sublimation design',
            'price': 3.00,
            'taxonomy_id': '77',
            'should_auto_renew': True,
            'when_made': f'2020_{datetime.datetime.now().year}',
            'publish_immediately': False,
            'one_image_for_video': False,
        }
    elif preset_name == 'clipart':
        return {
            'name': preset_name,
            'description': """High-quality clipart bundle. Instant download.
    Upon purchase, you will receive a digital download containing high-resolution PNG files compatible with all major design software, including Adobe Photoshop, Illustrator, and more.
    Please note that this is a digital product; no physical items will be shipped.""",
            'keywords': 'clipart,instant download,sublimation design, clip art',
            'price': 3.00,
            'taxonomy_id': '6844',
            'should_auto_renew': True,
            'when_made': f'2020_{datetime.datetime.now().year}',
            'publish_immediately': False,
            'one_image_for_video': False,
        }
    elif preset_name == 'qrcode':
        return {
            'name': preset_name,
            'description': """placeholder description for qrcode - modify""",
            'keywords': 'qr code,qrcode,personalized,custom',
            'price': 1.50,
            'taxonomy_id': '1304',
            'should_auto_renew': True,
            'when_made': f'2020_{datetime.datetime.now().year}',
            'publish_immediately': False,
        }
    elif preset_name == 'qrcode_square':
        return {
            'name': preset_name,
            'description': """placeholder description for qrcode square - modify""",
            'keywords': 'qr code,qrcode sticker,personalized,custom',
            'price': 1.50,
            'taxonomy_id': '1304',
            'should_auto_renew': True,
            'when_made': f'2020_{datetime.datetime.now().year}',
            'publish_immediately': False,
        }
    elif preset_name == 'qrcode_landscape':
        return {
            'name': preset_name,
            'description': """placeholder description for qrcode landscape - modify""",
            'keywords': 'qr code,qrcode,personalized,custom',
            'price': 1.50,
            'taxonomy_id': '1304',
            'should_auto_renew': True,
            'when_made': f'2020_{datetime.datetime.now().year}',
            'publish_immediately': False,
        }
    elif preset_name == 't-shirt':
        return {
            'name': preset_name,
            'description': """T-shirt with unique design. Lightweight, comfortable, ultra soft.""",
            'keywords': 't-shirt,apparel,tshirt,tee shirt',
            'price': 20.00,
            'quantity': 1,
            'taxonomy_id': '482',
            'should_auto_renew': True,
            'when_made': 'made_to_order',
            'publish_immediately': False,
            'one_image_for_video': False,
            'listing_type': 'physical',
            'variants': [  # t-shirt
                {
                    'property_name': 'Primary color',
                    'property_id': 200,
                    'value_ids': "1,2,4,6,7,9,10,11,3872138",
                    'values': "Black,Blue,Green,Orange,Pink,Red,White,Yellow,Sky blue",
                },
                {
                    'property_name': 'Size',
                    'property_id': 62809790533,
                    'value_ids': "2137,2139,2141,2144",
                    'values': "S,M,L,XL",
                    'scale_id': 51,
                },
            ]
        }
    elif preset_name == 't-shirt-woman':
        return {
            'name': preset_name,
            'description': """T-shirt for women with unique design. Lightweight, comfortable, ultra soft.""",
            'keywords': 't-shirt,apparel,tshirt,tee shirt,woman,lady',
            'price': 20.00,
            'quantity': 1,
            'taxonomy_id': '559',
            'should_auto_renew': True,
            'when_made': 'made_to_order',
            'publish_immediately': False,
            'one_image_for_video': False,
            'listing_type': 'physical',
            'variants': [  # t-shirt for women
                {
                    'property_name': 'Primary color',
                    'property_id': 200,
                    'value_ids': "1,2,4,6,7,9,10,11,3872138",
                    'values': "Black,Blue,Green,Orange,Pink,Red,White,Yellow,Sky blue",
                },
                {
                    'property_name': 'Size',
                    'property_id': 62809790533,
                    'value_ids': "2137,2139,2141,2144",
                    'values': "S,M,L,XL",
                    'scale_id': 51,
                },
            ]
        }
    elif preset_name == 't-shirt-boy':
        return {
            'name': preset_name,
            'description': """T-shirt for boys with unique design. Lightweight, comfortable, ultra soft.""",
            'keywords': 't-shirt,apparel,tshirt,tee shirt,kids,boys',
            'price': 20.00,
            'quantity': 1,
            'taxonomy_id': '11170',
            'should_auto_renew': True,
            'when_made': 'made_to_order',
            'publish_immediately': False,
            'one_image_for_video': False,
            'listing_type': 'physical',
            'variants': [  # t-shirt kids
                {
                    'property_name': 'Primary color',
                    'property_id': 200,
                    'value_ids': "1,2,5,4,6,7,9,10,11",
                    'values': "Black,Blue,Gray,Green,Orange,Pink,Red,White,Yellow",
                },
                {
                    'property_name': "Kids' clothing size",
                    'property_id': 52047899318,
                    'value_ids': "4445551,4445552,4445553,4445555,4445557,4445559,4445561",
                    'values': "1 YR,2 YRS,3/4 YRS,5/6 YRS,7/8 YRS,9/10 YRS,11/13 YRS",
                    'scale_id': None,
                },
            ],
            'personalization_instructions': 'Please provide the name and age you want to be added to the design'
        }
    elif preset_name == 't-shirt-girl':
        return {
            'name': preset_name,
            'description': """T-shirt for girls with unique design. Lightweight, comfortable, ultra soft.""",
            'keywords': 't-shirt,apparel,tshirt,tee shirt,kids,girls',
            'price': 20.00,
            'quantity': 1,
            'taxonomy_id': '11170',
            'should_auto_renew': True,
            'when_made': 'made_to_order',
            'publish_immediately': False,
            'one_image_for_video': False,
            'listing_type': 'physical',
            'variants': [  # t-shirt kids
                {
                    'property_name': 'Primary color',
                    'property_id': 200,
                    'value_ids': "1,2,5,4,6,7,9,10,11",
                    'values': "Black,Blue,Gray,Green,Orange,Pink,Red,White,Yellow",
                },
                {
                    'property_name': "Kids' clothing size",
                    'property_id': 52047899318,
                    'value_ids': "4445551,4445552,4445553,4445555,4445557,4445559,4445561",
                    'values': "1 YR,2 YRS,3/4 YRS,5/6 YRS,7/8 YRS,9/10 YRS,11/13 YRS",
                    'scale_id': None,
                },
            ],
            'personalization_instructions': 'Please provide the name and age you want to be added to the design'
        }
    elif preset_name == 't-shirt_small':
        return {
            'name': preset_name,
            'description': """T-shirt with unique, small graphic design. Lightweight, comfortable, ultra soft.""",
            'keywords': 't-shirt,apparel,tshirt,tee shirt,small graphic',
            'price': 20.00,
            'quantity': 1,
            'taxonomy_id': '482',
            'should_auto_renew': True,
            'when_made': 'made_to_order',
            'publish_immediately': False,
            'one_image_for_video': False,
            'listing_type': 'physical',
            'variants': [  # t-shirt
                {
                    'property_name': 'Primary color',
                    'property_id': 200,
                    'value_ids': "1,2,4,6,7,9,10,11,3872138",
                    'values': "Black,Blue,Green,Orange,Pink,Red,White,Yellow,Sky blue",
                },
                {
                    'property_name': 'Size',
                    'property_id': 62809790533,
                    'value_ids': "2137,2139,2141,2144",
                    'values': "S,M,L,XL",
                    'scale_id': 51,
                },
            ]
        }
    elif preset_name == 'hoodie':
        return {
            'name': preset_name,
            'description': """Hoodie with unique design. Lightweight, comfortable, ultra soft.""",
            'keywords': 'hoodie,apparel',
            'price': 30.00,
            'quantity': 1,
            'taxonomy_id': '1853',
            'should_auto_renew': True,
            'when_made': 'made_to_order',
            'publish_immediately': False,
            'one_image_for_video': False,
            'listing_type': 'physical',
            'variants': [  # hoodie
                {
                    'property_name': 'Primary color',
                    'property_id': 200,
                    'value_ids': "1,2,4,6,7,9,10,11,3872138",
                    'values': "Black,Blue,Green,Orange,Pink,Red,White,Yellow,Sky blue",
                },
                {
                    'property_name': 'Size',
                    'property_id': 62809790533,
                    'value_ids': "2137,2139,2141,2144",
                    'values': "S,M,L,XL",
                    'scale_id': 51,
                },
            ]
        }
    elif preset_name == 'hoodie_small':
        return {
            'name': preset_name,
            'description': """Hoodie with unique, small graphic design. Lightweight, comfortable, ultra soft.""",
            'keywords': 'hoodie,apparel,small graphic',
            'price': 30.00,
            'quantity': 1,
            'taxonomy_id': '1853',
            'should_auto_renew': True,
            'when_made': 'made_to_order',
            'publish_immediately': False,
            'one_image_for_video': False,
            'listing_type': 'physical',
            'variants': [  # hoodie
                {
                    'property_name': 'Primary color',
                    'property_id': 200,
                    'value_ids': "1,2,4,6,7,9,10,11,3872138",
                    'values': "Black,Blue,Green,Orange,Pink,Red,White,Yellow,Sky blue",
                },
                {
                    'property_name': 'Size',
                    'property_id': 62809790533,
                    'value_ids': "2137,2139,2141,2144",
                    'values': "S,M,L,XL",
                    'scale_id': 51,
                },
            ]
        }
    elif preset_name == 'sweatshirt':
        return {
            'name': preset_name,
            'description': """Sweatshirt with unique design. Lightweight, comfortable, ultra soft.""",
            'keywords': 'sweatshirt,apparel',
            'price': 30.00,
            'quantity': 1,
            'taxonomy_id': '2202',
            'should_auto_renew': True,
            'when_made': 'made_to_order',
            'publish_immediately': False,
            'one_image_for_video': False,
            'listing_type': 'physical',
            'variants': [  # sweatshirt
                {
                    'property_name': 'Primary color',
                    'property_id': 200,
                    'value_ids': "1,5,10,3872138,3872139,3872140,3872141,3872142",
                    'values': "Black,Gray,White,Sky blue,Mint,Sand,Indigo,Oxford grey",
                },
                {
                    'property_name': 'Size',
                    'property_id': 62809790533,
                    'value_ids': "2137,2139,2141,2144",
                    'values': "S,M,L,XL",
                    'scale_id': 51,
                },
            ]
        }
    elif preset_name == 'sweatshirt_small':
        return {
            'name': preset_name,
            'description': """Sweatshirt with unique, small graphic design. Lightweight, comfortable, ultra soft.""",
            'keywords': 'sweatshirt,apparel,small graphic',
            'price': 30.00,
            'quantity': 1,
            'taxonomy_id': '2202',
            'should_auto_renew': True,
            'when_made': 'made_to_order',
            'publish_immediately': False,
            'one_image_for_video': False,
            'listing_type': 'physical',
            'variants': [  # sweatshirt
                {
                    'property_name': 'Primary color',
                    'property_id': 200,
                    'value_ids': "1,5,10,3872138,3872139,3872140,3872141,3872142",
                    'values': "Black,Gray,White,Sky blue,Mint,Sand,Indigo,Oxford grey",
                },
                {
                    'property_name': 'Size',
                    'property_id': 62809790533,
                    'value_ids': "2137,2139,2141,2144",
                    'values': "S,M,L,XL",
                    'scale_id': 51,
                },
            ]
        }


async def create_preview_image_defaults(preset):
    if preset.name == 'generic' or 'custom' in preset.name:
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=1, type='collage_squares',
                                               watermark=False,
                                               line_1_text='Instant download', line_2_text='Digital art',
                                               font_color='#ffffff', background_color='#000000',
                                               background_transparency=0.5)

        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=2, type='collage_squares',
                                               watermark=False)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=3, type='image', watermark=True,
                                               watermark_text='preview')
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=4, type='image', watermark=True,
                                               watermark_text='preview')
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=5, type='image', watermark=True,
                                               watermark_text='preview')
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=6, type='image', watermark=True,
                                               watermark_text='preview')
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=7, type='image', watermark=True,
                                               watermark_text='preview')
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=8, type='image', watermark=True,
                                               watermark_text='preview')
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=9, type='image', watermark=True,
                                               watermark_text='preview')
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=10, type='image', watermark=True,
                                               watermark_text='preview')

    elif preset.name == 'digital_paper':
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=1, type='collage_rectangles',
                                               watermark=False,
                                               line_1_text='Digital Paper',
                                               line_2_text='High quality 4000x4000 px tiles',
                                               line_3_text='Check it now!',
                                               line_1_font_name='KaushanScript', line_2_font_name='KaushanScript',
                                               line_3_font_name='ClickerScript',
                                               font_color='#000000', background_color='#ffffff',
                                               background_transparency=0.25)

        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=2, type='image', watermark=True,
                                               watermark_text='preview')
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=3, type='image', watermark=True,
                                               watermark_text='preview')
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=4, type='image', watermark=True,
                                               watermark_text='preview')
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=5, type='image', watermark=True,
                                               watermark_text='preview')
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=6, type='image', watermark=True,
                                               watermark_text='preview')
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=7, type='image', watermark=True,
                                               watermark_text='preview')
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=8, type='image', watermark=True,
                                               watermark_text='preview')
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=9, type='image', watermark=True,
                                               watermark_text='preview')
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=10, type='image', watermark=True,
                                               watermark_text='preview')

    elif preset.name == 'wall_art':
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=1, type='wallart_mockup',
                                               watermark=False)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=2, type='wallart_mockup',
                                               watermark=False)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=3, type='wallart_mockup',
                                               watermark=False)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=4, type='wallart_mockup',
                                               watermark=False)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=5, type='wallart_mockup',
                                               watermark=False)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=6, type='wallart_mockup',
                                               watermark=False)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=7, type='collage_ar', watermark=False)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=8, type='wallart_mockup',
                                               watermark=False,
                                               line_1_text='Printable wall art', line_1_font_name='KaushanScript',
                                               font_color='#000000', background_color='#ffffff',
                                               background_transparency=0.25)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=9, type='wallart_mockup',
                                               watermark=False,
                                               line_1_text='Included versions for common frame sizes',
                                               line_1_font_name='KaushanScript',
                                               font_color='#000000', background_color='#ffffff',
                                               background_transparency=0.25)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=10, type='wallart_mockup',
                                               watermark=False)

    elif preset.name == 'tumbler_wrap':
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=1, type='tumbler_mockup',
                                               watermark=False)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=2, type='tumbler_mockup',
                                               watermark=False, line_1_text='Tumbler wrap design',
                                               line_1_font_name='KaushanScript',
                                               line_2_text='Digital download', line_2_font_name='KaushanScript',
                                               font_color='#000000', background_color='#ffffff',
                                               background_transparency=0.25)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=3, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=4, type='tumbler_mockup',
                                               watermark=False)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=5, type='tumbler_mockup',
                                               watermark=False)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=6, type='tumbler_mockup',
                                               watermark=False)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=7, type='tumbler_mockup',
                                               watermark=False)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=8, type='tumbler_mockup',
                                               watermark=False)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=9, type='tumbler_mockup',
                                               watermark=False)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=10, type='collage_squares',
                                               watermark=False, line_1_text='Designs included',
                                               line_1_font_name='KaushanScript',
                                               font_color='#000000', background_color='#ffffff',
                                               background_transparency=0.25)

    elif preset.name == 'clipart':
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=1, type='collage_original',
                                               watermark=False)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=2, type='collage_original',
                                               watermark=False, line_1_text='Clipart bundle',
                                               line_1_font_name='KaushanScript',
                                               line_2_text='Digital download', line_2_font_name='KaushanScript',
                                               font_color='#000000', background_color='#ffffff', )
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=3, type='mug_mockup',
                                               watermark=False)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=4, type='tshirt_mockup',
                                               watermark=False)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=5, type='mug_mockup',
                                               watermark=False)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=6, type='tshirt_mockup',
                                               watermark=False)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=7, type='mug_mockup',
                                               watermark=False)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=8, type='tshirt_mockup',
                                               watermark=False)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=9, type='mug_mockup',
                                               watermark=False)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=10, type='tshirt_mockup',
                                               watermark=False)
    elif 'qrcode' in preset.name:
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=1, type='image', watermark=False),
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=2, type='image', watermark=False),
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=3, type='image', watermark=False),
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=4, type='image', watermark=False),
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=5, type='image', watermark=False),
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=6, type='image', watermark=False),
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=7, type='image', watermark=False),
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=8, type='image', watermark=False),
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=9, type='image', watermark=False),
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=10, type='image', watermark=False),


    elif preset.name == 't-shirt':
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=1, type='tshirt_mockup',
                                               watermark=False)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=2, type='tshirt_collage',
                                               watermark=False)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=3, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=4, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=5, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=6, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=7, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=8, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=9, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=10, type='image',
                                               watermark=True)

    elif preset.name == 't-shirt-woman':
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=1, type='tshirt_woman_mockup',
                                               watermark=False)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=2, type='tshirt_woman_collage',
                                               watermark=False)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=3, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=4, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=5, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=6, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=7, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=8, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=9, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=10, type='image',
                                               watermark=True)

    elif preset.name == 't-shirt-boy':
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=1, type='tshirt_boy_mockup',
                                               watermark=False)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=2, type='tshirt_boy_collage',
                                               watermark=False)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=3, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=4, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=5, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=6, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=7, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=8, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=9, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=10, type='image',
                                               watermark=True)
    elif preset.name == 't-shirt-girl':
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=1, type='tshirt_girl_mockup',
                                               watermark=False)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=2, type='tshirt_girl_collage',
                                               watermark=False)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=3, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=4, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=5, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=6, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=7, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=8, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=9, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=10, type='image',
                                               watermark=True)

    elif preset.name == 't-shirt_small':
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=1, type='tshirt_mockup',
                                               watermark=False, design_size='small')
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=2, type='tshirt_collage',
                                               watermark=False, design_size='small')
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=3, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=4, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=5, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=6, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=7, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=8, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=9, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=10, type='image',
                                               watermark=True)

    elif preset.name == 'hoodie':
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=1, type='hoodie_mockup',
                                               watermark=False)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=2, type='hoodie_collage',
                                               watermark=False)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=3, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=4, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=5, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=6, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=7, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=8, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=9, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=10, type='image',
                                               watermark=True)

    elif preset.name == 'hoodie_small':
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=1, type='hoodie_mockup',
                                               watermark=False, design_size='small')
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=2, type='hoodie_collage',
                                               watermark=False, design_size='small')
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=3, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=4, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=5, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=6, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=7, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=8, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=9, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=10, type='image',
                                               watermark=True)

    elif preset.name == 'sweatshirt':
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=1, type='sweatshirt_mockup',
                                               watermark=False)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=2, type='sweatshirt_collage',
                                               watermark=False)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=3, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=4, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=5, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=6, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=7, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=8, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=9, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=10, type='image',
                                               watermark=True)

    elif preset.name == 'sweatshirt_small':
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=1, type='sweatshirt_mockup',
                                               watermark=False, design_size='small')
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=2, type='sweatshirt_collage',
                                               watermark=False, design_size='small')
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=3, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=4, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=5, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=6, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=7, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=8, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=9, type='image',
                                               watermark=True)
        await EtsyPreviewImage.objects.acreate(etsy_preset=preset, preview_number=10, type='image',
                                               watermark=True)
