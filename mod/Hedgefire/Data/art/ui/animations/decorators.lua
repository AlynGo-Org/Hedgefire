Animations =  
{
	 
	{
		name = "suppressed_flash",
		length = 0.50000,
		playback = "Repeat",
		Elements =  
		{
			 
			{
				Binding =  
				{
					 
					{
						name = "Decorators",
						nodeType = "Screen",
					},
					 
					{
						nodeType = "Widget",
					},
					 
					{
						name = "squad_decorator_suppressed",
						nodeType = "Widget",
					},
					 
					{
						name = "suppressed",
						nodeType = "Art",
					},
				},
				Channels =  
				{
					visibility =  
					{
						KeyFrames =  
						{
							 
							{
								value = true,
								time = 0,
							},
							 
							{
								value = false,
								time = 0.70000,
							},
						},
						data_type = "absolute",
					},
				},
			},
			 
			{
				Binding =  
				{
					 
					{
						name = "Decorators",
						nodeType = "Screen",
					},
					 
					{
						nodeType = "Widget",
					},
					 
					{
						name = "squad_decorator_icon_S",
						nodeType = "Widget",
					},
					 
					{
						name = "suppressed",
						nodeType = "Art",
					},
				},
				Channels =  
				{
					visibility =  
					{
						KeyFrames =  
						{
							 
							{
								value = true,
								time = 0,
							},
							 
							{
								value = false,
								time = 0.70000,
							},
						},
						data_type = "absolute",
					},
				},
			},
		},
	},
	 
	{
		name = "pinned_flash",
		length = 0.50000,
		playback = "Repeat",
		Elements =  
		{
			 
			{
				Binding =  
				{
					 
					{
						name = "Decorators",
						nodeType = "Screen",
					},
					 
					{
						nodeType = "Widget",
					},
					 
					{
						name = "squad_decorator_suppressed",
						nodeType = "Widget",
					},
					 
					{
						name = "pinned",
						nodeType = "Art",
					},
				},
				Channels =  
				{
					visibility =  
					{
						KeyFrames =  
						{
							 
							{
								value = true,
								time = 0,
							},
							 
							{
								value = false,
								time = 0.50000,
							},
						},
						data_type = "absolute",
					},
				},
			},
			 
			{
				Binding =  
				{
					 
					{
						name = "Decorators",
						nodeType = "Screen",
					},
					 
					{
						nodeType = "Widget",
					},
					 
					{
						name = "squad_decorator_icon_S",
						nodeType = "Widget",
					},
					 
					{
						name = "pinned",
						nodeType = "Art",
					},
				},
				Channels =  
				{
					visibility =  
					{
						KeyFrames =  
						{
							 
							{
								value = true,
								time = 0,
							},
							 
							{
								value = false,
								time = 0.50000,
							},
						},
						data_type = "absolute",
					},
				},
			},
		},
	},
	 
	{
		name = "repair_pulse",
		length = 1,
		playback = "Repeat",
		Elements =  
		{
			 
			{
				Binding =  
				{
					 
					{
						nodeType = "Screen",
					},
					 
					{
						nodeType = "Widget",
					},
				},
				Channels =  
				{
					alpha =  
					{
						KeyFrames =  
						{
							 
							{
								value = 1,
								time = 0,
							},
							 
							{
								value = 0.60000,
								time = 1,
							},
						},
						data_type = "absolute",
					},
				},
			},
		},
	},
	 
	{
		name = "aura_pulse",
		length = 1,
		playback = "Repeat",
		Elements =  
		{
			 
			{
				Binding =  
				{
					 
					{
						name = "Decorators",
						nodeType = "Screen",
					},
					 
					{
						nodeType = "Widget",
					},
					 
					{
						name = "squad_decorator_ui",
						nodeType = "Widget",
					},
					 
					{
						name = "squad_animated_aura",
						nodeType = "Art",
					},
				},
				Channels =  
				{
					colour =  
					{
						KeyFrames =  
						{
							 
							{
								value =  
								{
									1,
									1,
									1,
									0,
								},
								time = 0.94444,
							},
						},
						data_type = "absolute",
					},
					size =  
					{
						KeyFrames =  
						{
							 
							{
								value =  
								{
									0.39575,
									0.73726,
								},
								time = 0.94444,
							},
						},
						data_type = "relative",
					},
					position =  
					{
						KeyFrames =  
						{
							 
							{
								value =  
								{
									-0.19069,
									-0.30130,
								},
								time = 0.94444,
							},
						},
						data_type = "relative",
					},
				},
			},
		},
	},
	 
	{
		name = "vehicle_aura_pulse",
		length = 0.50000,
		playback = "Repeat",
		Elements =  
		{
			 
			{
				Binding =  
				{
					 
					{
						name = "Decorators",
						nodeType = "Screen",
					},
					 
					{
						nodeType = "Widget",
					},
					 
					{
						name = "vehicle_decorator_ui",
						nodeType = "Widget",
					},
					 
					{
						name = "vehicle_animated_aura",
						nodeType = "Art",
					},
				},
				Channels =  
				{
					colour =  
					{
						KeyFrames =  
						{
							 
							{
								value =  
								{
									1,
									1,
									1,
									0,
								},
								time = 0.94444,
							},
						},
						data_type = "absolute",
					},
					size =  
					{
						KeyFrames =  
						{
							 
							{
								value =  
								{
									0.28992,
									0.35526,
								},
								time = 0.94444,
							},
						},
						data_type = "relative",
					},
					position =  
					{
						KeyFrames =  
						{
							 
							{
								value =  
								{
									-0.14123,
									-0.17372,
								},
								time = 0.94444,
							},
						},
						data_type = "relative",
					},
				},
			},
		},
	},
	 
	{
		name = "aura_ring1",
		length = 3.0,
		playback = "Repeat",
		Elements =  
		{
			 
			{
				Binding =  
				{
					 
					{
						name = "Decorators",
						nodeType = "Screen",
					},
					 
					{
						nodeType = "Widget",
					},
					 
					{
						name = "squad_decorator_ui",
						nodeType = "Widget",
					},
					 
					{
						name = "animated_aura1",
						nodeType = "Art",
					},
				},
				Channels =  
				{
					colour =  
					{
						KeyFrames =  
						{
							 
							{
								value =  
								{
									1,
									1,
									1,
									1,
								},
								time = 0.0,
							},
							{
								value =  
								{
									1,
									1,
									1,
									1,
								},
								time = 0.4,
							},		
							{
								value =  
								{
									1,
									1,
									1,
									0,
								},
								time = 0.7,
							},
						},
						data_type = "absolute",
					},
					size =  
					{
						KeyFrames =  
						{
							 
							{
								value =  
								{
									-0.499,
									-0.369,
								},
								time = 0.0,
							},
							{
								value =  
								{
									-0.499,
									-0.369,
								},
								time = 0.3,
							},							 
							{
								value =  
								{
									0.0,
									0.0,
								},
								time = 0.8,
							},
						},
						data_type = "relative",
					},
					position =  
					{
						KeyFrames =  
						{
							 
							{
								value =  
								{
									0.25,
									0.25,
								},
								time = 0.0,
							},
							{
								value =  
								{
									0.25,
									0.25,
								},
								time = 0.3,
							},
							{
								value =  
								{
									0.0,
									0.05,
								},
								time = 0.8,
							},
						},
						data_type = "relative",
					},
				},
			},
		},
	},
	 
	{
		name = "aura_ring2",
		length = 3.0,
		playback = "Repeat",
		Elements =  
		{
			 
			{
				Binding =  
				{
					 
					{
						name = "Decorators",
						nodeType = "Screen",
					},
					 
					{
						nodeType = "Widget",
					},
					 
					{
						name = "squad_decorator_ui",
						nodeType = "Widget",
					},
					 
					{
						name = "animated_aura2",
						nodeType = "Art",
					},
				},
				Channels =  
				{
					colour =  
					{
						KeyFrames =  
						{
							 
							{
								value =  
								{
									1,
									1,
									1,
									1,
								},
								time = 0.0,
							},
							{
								value =  
								{
									1,
									1,
									1,
									1,
								},
								time = 0.5,
							},
							{
								value =  
								{
									1,
									1,
									1,
									0,
								},
								time = 0.8,
							},
						},
						data_type = "absolute",
					},
					size =  
					{
						KeyFrames =  
						{
							
							{
								value =  
								{
									-0.499,
									-0.369,
								},
								time = 0.0,
							},							
							{
								value =  
								{
									-0.499,
									-0.369,
								},
								time = 0.4,
							},							 
							{
								value =  
								{
									0.0,
									0.0,
								},
								time = 0.9,
							},
						},
						data_type = "relative",
					},
					position =  
					{
						KeyFrames =  
						{

							{
								value =  
								{
									0.25,
									0.25,
								},
								time = 0.0,
							},
							{
								value =  
								{
									0.25,
									0.25,
								},
								time = 0.4,
							},
							{
								value =  
								{
									0.0,
									0.05,
								},
								time = 0.9,
							},
						},
						data_type = "relative",
					},
				},
			},
		},
	},
	 
	{
		name = "aura_ring3",
		length = 3.0,
		playback = "Repeat",
		Elements =  
		{
			 
			{
				Binding =  
				{
					 
					{
						name = "Decorators",
						nodeType = "Screen",
					},
					 
					{
						nodeType = "Widget",
					},
					 
					{
						name = "squad_decorator_ui",
						nodeType = "Widget",
					},
					 
					{
						name = "animated_aura3",
						nodeType = "Art",
					},
				},
				Channels =  
				{
					colour =  
					{
						KeyFrames =  
						{
							 
							{
								value =  
								{
									1,
									1,
									1,
									1,
								},
								time = 0.0,
							},
							{
								value =  
								{
									1,
									1,
									1,
									1,
								},
								time = 0.6,
							},
							{
								value =  
								{
									1,
									1,
									1,
									0,
								},
								time = 0.9,
							},
						},
						data_type = "absolute",
					},
					size =  
					{
						KeyFrames =  
						{
							{
								value =  
								{
									-0.499,
									-0.369,
								},
								time = 0.0,
							},							
							{
								value =  
								{
									-0.499,
									-0.369,
								},
								time = 0.5,
							},							 
							{
								value =  
								{
									0.0,
									0.0,
								},
								time = 0.99,
							},
						},
						data_type = "relative",
					},
					position =  
					{
						KeyFrames =  
						{
							 
							{
								value =  
								{
									0.25,
									0.25,
								},
								time = 0.0,
							},
							{
								value =  
								{
									0.25,
									0.25,
								},
								time = 0.5,
							},
							{
								value =  
								{
									0.0,
									0.05,
								},
								time = 0.99,
							},
						},
						data_type = "relative",
					},
				},
			},
		},
	},
	
	{
		name = "vehicle_aura_ring1",
		length = 3.0,
		playback = "Repeat",
		Elements =  
		{
			 
			{
				Binding =  
				{
					 
					{
						name = "Decorators",
						nodeType = "Screen",
					},
					 
					{
						nodeType = "Widget",
					},
					 
					{
						name = "vehicle_decorator_ui",
						nodeType = "Widget",
					},
					 
					{
						name = "animated_aura1",
						nodeType = "Art",
					},
				},
				Channels =  
				{
					colour =  
					{
						KeyFrames =  
						{
							 
							{
								value =  
								{
									1,
									1,
									1,
									1,
								},
								time = 0.0,
							},
							{
								value =  
								{
									1,
									1,
									1,
									1,
								},
								time = 0.4,
							},		
							{
								value =  
								{
									1,
									1,
									1,
									0,
								},
								time = 0.7,
							},
						},
						data_type = "absolute",
					},
					size =  
					{
						KeyFrames =  
						{
							 
							{
								value =  
								{
									-0.774,
									-0.774,
								},
								time = 0.0,
							},
							{
								value =  
								{
									-0.774,
									-0.774,
								},
								time = 0.3,
							},							 
							{
								value =  
								{
									0.0,
									0.0,
								},
								time = 0.8,
							},
						},
						data_type = "relative",
					},
					position =  
					{
						KeyFrames =  
						{
							 
							{
								value =  
								{
									0.38,
									0.38,
								},
								time = 0.0,
							},
							{
								value =  
								{
									0.38,
									0.38,
								},
								time = 0.3,
							},
							{
								value =  
								{
									0.0,
									0.0,
								},
								time = 0.8,
							},
						},
						data_type = "relative",
					},
				},
			},
		},
	},
	 
	{
		name = "vehicle_aura_ring2",
		length = 3.0,
		playback = "Repeat",
		Elements =  
		{
			 
			{
				Binding =  
				{
					 
					{
						name = "Decorators",
						nodeType = "Screen",
					},
					 
					{
						nodeType = "Widget",
					},
					 
					{
						name = "vehicle_decorator_ui",
						nodeType = "Widget",
					},
					 
					{
						name = "animated_aura2",
						nodeType = "Art",
					},
				},
				Channels =  
				{
					colour =  
					{
						KeyFrames =  
						{
							 
							{
								value =  
								{
									1,
									1,
									1,
									1,
								},
								time = 0.0,
							},
							{
								value =  
								{
									1,
									1,
									1,
									1,
								},
								time = 0.5,
							},
							{
								value =  
								{
									1,
									1,
									1,
									0,
								},
								time = 0.8,
							},
						},
						data_type = "absolute",
					},
					size =  
					{
						KeyFrames =  
						{
							
							{
								value =  
								{
									-0.774,
									-0.774,
								},
								time = 0.0,
							},							
							{
								value =  
								{
									-0.774,
									-0.774,
								},
								time = 0.4,
							},							 
							{
								value =  
								{
									0.0,
									0.0,
								},
								time = 0.9,
							},
						},
						data_type = "relative",
					},
					position =  
					{
						KeyFrames =  
						{

							{
								value =  
								{
									0.38,
									0.38,
								},
								time = 0.0,
							},
							{
								value =  
								{
									0.38,
									0.38,
								},
								time = 0.4,
							},
							{
								value =  
								{
									0.0,
									0.0,
								},
								time = 0.9,
							},
						},
						data_type = "relative",
					},
				},
			},
		},
	},
	 
	{
		name = "vehicle_aura_ring3",
		length = 3.0,
		playback = "Repeat",
		Elements =  
		{
			 
			{
				Binding =  
				{
					 
					{
						name = "Decorators",
						nodeType = "Screen",
					},
					 
					{
						nodeType = "Widget",
					},
					 
					{
						name = "vehicle_decorator_ui",
						nodeType = "Widget",
					},
					 
					{
						name = "animated_aura3",
						nodeType = "Art",
					},
				},
				Channels =  
				{
					colour =  
					{
						KeyFrames =  
						{
							 
							{
								value =  
								{
									1,
									1,
									1,
									1,
								},
								time = 0.0,
							},
							{
								value =  
								{
									1,
									1,
									1,
									1,
								},
								time = 0.6,
							},
							{
								value =  
								{
									1,
									1,
									1,
									0,
								},
								time = 0.9,
							},
						},
						data_type = "absolute",
					},
					size =  
					{
						KeyFrames =  
						{
							{
								value =  
								{
									-0.774,
									-0.774,
								},
								time = 0.0,
							},							
							{
								value =  
								{
									-0.774,
									-0.774,
								},
								time = 0.5,
							},							 
							{
								value =  
								{
									0.0,
									0.0,
								},
								time = 0.99,
							},
						},
						data_type = "relative",
					},
					position =  
					{
						KeyFrames =  
						{
							 
							{
								value =  
								{
									0.38,
									0.38,
								},
								time = 0.0,
							},
							{
								value =  
								{
									0.38,
									0.38,
								},
								time = 0.5,
							},
							{
								value =  
								{
									0.0,
									0.0,
								},
								time = 0.99,
							},
						},
						data_type = "relative",
					},
				},
			},
		},
	},
	
	{
		name = "squad_upgrade_flash1",
		length = 2.5,
		playback = "Repeat",
		Elements =  
		{
			 
			{
				Binding =  
				{
					 
					{
						name = "Decorators",
						nodeType = "Screen",
					},
					 
					{
						nodeType = "Widget",
					},
					 
					{
						name = "squad_decorator_ui",
						nodeType = "Widget",
					},
					 
					{
						name = "upgrade_indicator01",
						nodeType = "Art",
					},
				},
				Channels =  
				{
					alpha =  
					{
						KeyFrames =  
						{
							 
							{
								value = 0.8,
								time = 0.0,
							},
							 
							{
								value = 0.0,
								time = 0.3,
							},

						},
						data_type = "absolute",
					},
				},
			},
		},
	},
	
	{
		name = "squad_upgrade_flash2",
		length = 2.5,
		playback = "Repeat",
		Elements =  
		{
			 
			{
				Binding =  
				{
					 
					{
						name = "Decorators",
						nodeType = "Screen",
					},
					 
					{
						nodeType = "Widget",
					},
					 
					{
						name = "squad_decorator_ui",
						nodeType = "Widget",
					},
					 
					{
						name = "upgrade_indicator02",
						nodeType = "Art",
					},
				},
				Channels =  
				{
					alpha =  
					{
						KeyFrames =  
						{
							 
							{
								value = 0.8,
								time = 0.0,
							},
							 
							{
								value = 0.0,
								time = 0.3,
							},

						},
						data_type = "absolute",
					},
				},
			},
		},
	},
	
	{
		name = "squad_upgrade_flash3",
		length = 2.5,
		playback = "Repeat",
		Elements =  
		{
			 
			{
				Binding =  
				{
					 
					{
						name = "Decorators",
						nodeType = "Screen",
					},
					 
					{
						nodeType = "Widget",
					},
					 
					{
						name = "squad_decorator_ui",
						nodeType = "Widget",
					},
					 
					{
						name = "upgrade_indicator03",
						nodeType = "Art",
					},
				},
				Channels =  
				{
					alpha =  
					{
						KeyFrames =  
						{
							 
							{
								value = 0.8,
								time = 0.0,
							},
							 
							{
								value = 0.0,
								time = 0.3,
							},

						},
						data_type = "absolute",
					},
				},
			},
		},
	},
	
	{
		name = "squad_upgrade_flash4",
		length = 2.5,
		playback = "Repeat",
		Elements =  
		{
			 
			{
				Binding =  
				{
					 
					{
						name = "Decorators",
						nodeType = "Screen",
					},
					 
					{
						nodeType = "Widget",
					},
					 
					{
						name = "squad_decorator_ui",
						nodeType = "Widget",
					},
					 
					{
						name = "upgrade_indicator04",
						nodeType = "Art",
					},
				},
				Channels =  
				{
					alpha =  
					{
						KeyFrames =  
						{
							 
							{
								value = 0.8,
								time = 0.0,
							},
							 
							{
								value = 0.0,
								time = 0.3,
							},

						},
						data_type = "absolute",
					},
				},
			},
		},
	},
	
	{
		name = "squad_upgrade_flash5",
		length = 2.5,
		playback = "Repeat",
		Elements =  
		{
			 
			{
				Binding =  
				{
					 
					{
						name = "Decorators",
						nodeType = "Screen",
					},
					 
					{
						nodeType = "Widget",
					},
					 
					{
						name = "squad_decorator_ui",
						nodeType = "Widget",
					},
					 
					{
						name = "upgrade_indicator05",
						nodeType = "Art",
					},
				},
				Channels =  
				{
					alpha =  
					{
						KeyFrames =  
						{
							 
							{
								value = 0.8,
								time = 0.0,
							},
							 
							{
								value = 0.0,
								time = 0.3,
							},

						},
						data_type = "absolute",
					},
				},
			},
		},
	},
	
	{
		name = "vehicle_upgrade_flash1",
		length = 2.5,
		playback = "Repeat",
		Elements =  
		{
			 
			{
				Binding =  
				{
					 
					{
						name = "Decorators",
						nodeType = "Screen",
					},
					 
					{
						nodeType = "Widget",
					},
					 
					{
						name = "vehicle_decorator_ui",
						nodeType = "Widget",
					},
					 
					{
						name = "upgrade_indicator01",
						nodeType = "Art",
					},
				},
				Channels =  
				{
					alpha =  
					{
						KeyFrames =  
						{
							 
							{
								value = 0.8,
								time = 0.0,
							},
							 
							{
								value = 0.0,
								time = 0.3,
							},

						},
						data_type = "absolute",
					},
				},
			},
		},
	},
	
	{
		name = "vehicle_upgrade_flash2",
		length = 2.5,
		playback = "Repeat",
		Elements =  
		{
			 
			{
				Binding =  
				{
					 
					{
						name = "Decorators",
						nodeType = "Screen",
					},
					 
					{
						nodeType = "Widget",
					},
					 
					{
						name = "vehicle_decorator_ui",
						nodeType = "Widget",
					},
					 
					{
						name = "upgrade_indicator02",
						nodeType = "Art",
					},
				},
				Channels =  
				{
					alpha =  
					{
						KeyFrames =  
						{
							 
							{
								value = 0.8,
								time = 0.0,
							},
							 
							{
								value = 0.0,
								time = 0.3,
							},

						},
						data_type = "absolute",
					},
				},
			},
		},
	},
	
	{
		name = "vehicle_upgrade_flash3",
		length = 2.5,
		playback = "Repeat",
		Elements =  
		{
			 
			{
				Binding =  
				{
					 
					{
						name = "Decorators",
						nodeType = "Screen",
					},
					 
					{
						nodeType = "Widget",
					},
					 
					{
						name = "vehicle_decorator_ui",
						nodeType = "Widget",
					},
					 
					{
						name = "upgrade_indicator03",
						nodeType = "Art",
					},
				},
				Channels =  
				{
					alpha =  
					{
						KeyFrames =  
						{
							 
							{
								value = 0.8,
								time = 0.0,
							},
							 
							{
								value = 0.0,
								time = 0.3,
							},

						},
						data_type = "absolute",
					},
				},
			},
		},
	},
	
	{
		name = "vehicle_upgrade_flash4",
		length = 2.5,
		playback = "Repeat",
		Elements =  
		{
			 
			{
				Binding =  
				{
					 
					{
						name = "Decorators",
						nodeType = "Screen",
					},
					 
					{
						nodeType = "Widget",
					},
					 
					{
						name = "vehicle_decorator_ui",
						nodeType = "Widget",
					},
					 
					{
						name = "upgrade_indicator04",
						nodeType = "Art",
					},
				},
				Channels =  
				{
					alpha =  
					{
						KeyFrames =  
						{
							 
							{
								value = 0.8,
								time = 0.0,
							},
							 
							{
								value = 0.0,
								time = 0.3,
							},

						},
						data_type = "absolute",
					},
				},
			},
		},
	},
	
	{
		name = "vehicle_upgrade_flash5",
		length = 2.5,
		playback = "Repeat",
		Elements =  
		{
			 
			{
				Binding =  
				{
					 
					{
						name = "Decorators",
						nodeType = "Screen",
					},
					 
					{
						nodeType = "Widget",
					},
					 
					{
						name = "vehicle_decorator_ui",
						nodeType = "Widget",
					},
					 
					{
						name = "upgrade_indicator05",
						nodeType = "Art",
					},
				},
				Channels =  
				{
					alpha =  
					{
						KeyFrames =  
						{
							 
							{
								value = 0.8,
								time = 0.0,
							},
							 
							{
								value = 0.0,
								time = 0.3,
							},

						},
						data_type = "absolute",
					},
				},
			},
		},
	},
	
	{
		name = "squad_aura_alpha_pulse",
		length = 1,
		playback = "Repeat",
		Elements =  
		{
			 
			{
				Binding =  
				{
					 
					{
						name = "Decorators",
						nodeType = "Screen",
					},
					 
					{
						nodeType = "Widget",
					},
					 
					{
						name = "squad_decorator_ui",
						nodeType = "Widget",
					},
					 
					{
						name = "squad_animated_aura",
						nodeType = "Art",
					},
				},
				Channels =  
				{
					colour =  
					{
						KeyFrames =  
						{
							{
								value =  
								{
									1,
									1,
									1,
									0.3,
								},
								time = 0.0,
							},
							{
								value =  
								{
									1,
									1,
									1,
									0.6,
								},
								time = 0.5,
							},
							{
								value =  
								{
									1,
									1,
									1,
									0.3,
								},
								time = 0.99,
							},
						},
						data_type = "absolute",
					},
				},
			},
		},
	},
	
	{
		name = "vehicle_aura_alpha_pulse",
		length = 1,
		playback = "Repeat",
		Elements =  
		{
			 
			{
				Binding =  
				{
					 
					{
						name = "Decorators",
						nodeType = "Screen",
					},
					 
					{
						nodeType = "Widget",
					},
					 
					{
						name = "vehicle_decorator_ui",
						nodeType = "Widget",
					},
					 
					{
						name = "vehicle_animated_aura",
						nodeType = "Art",
					},
				},
				Channels =  
				{
					colour =  
					{
						KeyFrames =  
						{
							{
								value =  
								{
									1,
									1,
									1,
									0.3,
								},
								time = 0.0,
							},
							{
								value =  
								{
									1,
									1,
									1,
									0.6,
								},
								time = 0.5,
							},
							{
								value =  
								{
									1,
									1,
									1,
									0.3,
								},
								time = 0.99,
							},
						},
						data_type = "absolute",
					},
				},
			},
		},
	},
	
	{
		name = "squad_star_alpha_pulse",
		length = 1,
		playback = "Once",
		Elements =  
		{
			 
			{
				Binding =  
				{
					 
					{
						name = "Decorators",
						nodeType = "Screen",
					},
					 
					{
						nodeType = "Widget",
					},
					 
					{
						name = "squad_decorator_ui",
						nodeType = "Widget",
					},
					 
					{
						name = "squad_aura",
						nodeType = "Art",
					},
				},
				Channels =  
				{
					visibility =  
					{
						KeyFrames =  
						{
							 
							{
								value = false,
								time = 0,
							},
							{
								value = true,
								time = 0.1,
							},
							 
							{
								value = false,
								time = 0.2,
							},
							{
								value = true,
								time = 0.3,
							},
							{
								value = false,
								time = 0.4,
							},
							{
								value = true,
								time = 0.5,
							},
							{
								value = false,
								time = 0.6,
							},
							{
								value = true,
								time = 0.7,
							},
						},
						data_type = "absolute",
					},
				},
			},
		},
	},
	
	{
		name = "vehicle_star_alpha_pulse",
		length = 1,
		playback = "Once",
		Elements =  
		{
			 
			{
				Binding =  
				{
					 
					{
						name = "Decorators",
						nodeType = "Screen",
					},
					 
					{
						nodeType = "Widget",
					},
					 
					{
						name = "vehicle_decorator_ui",
						nodeType = "Widget",
					},
					 
					{
						name = "vehicle_aura",
						nodeType = "Art",
					},
				},
				Channels =  
				{
					visibility =  
					{
						KeyFrames =  
						{
							 
							{
								value = false,
								time = 0,
							},
							{
								value = true,
								time = 0.1,
							},
							 
							{
								value = false,
								time = 0.2,
							},
							{
								value = true,
								time = 0.3,
							},
							{
								value = false,
								time = 0.4,
							},
							{
								value = true,
								time = 0.5,
							},
							{
								value = false,
								time = 0.6,
							},
							{
								value = true,
								time = 0.7,
							},
						},
						data_type = "absolute",
					},
				},
			},
		},
	},
}
