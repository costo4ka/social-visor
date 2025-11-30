"use client"

import { Container, Box, Button, Text, IconButton, Flex } from "@chakra-ui/react"
import {
    Field,
    Fieldset,
    Input,
    Textarea,
    Select,
    Portal,
    createListCollection,
} from "@chakra-ui/react"
import { createFileRoute } from "@tanstack/react-router"
import { LuMenu } from "react-icons/lu"
import { groupBy } from "es-toolkit"

/* --- Коллекция Select --- */

const platformCollection = createListCollection({
    items: [
        { label: "Telegram", value: "telegram", category: "Соцсети" },
        { label: "VK", value: "vk", category: "Соцсети" },
        { label: "Instagram", value: "instagram", category: "Соцсети" },
        { label: "TikTok", value: "tiktok", category: "Соцсети" },
        { label: "YouTube", value: "youtube", category: "Видео" },
        { label: "Реклама", value: "ads", category: "Маркетинг" },
    ],
})

const platformCategories = Object.entries(
    groupBy(platformCollection.items, (item) => item.category),
)

export const Route = createFileRoute("/_layout/")({
    component: Dashboard,
})

function Dashboard() {
    interface AudienceBlockProps {
        legend: string
        titleLabel: string
        titleName: string
        descLabel: string
        descName: string
    }

const AudienceBlock: React.FC<AudienceBlockProps> = ({
  legend,
  titleLabel,
  titleName,
  descLabel,
  descName,
}) => {
  return (
    <Box position="relative" mb="6">

      <Fieldset.Root> {}

        <Fieldset.Legend fontSize="lg" fontWeight="bold">{legend}</Fieldset.Legend>

        <Field.Root>
          <Field.Label fontSize="lg">{titleLabel}</Field.Label>
          <Input name={titleName} fontSize="lg" h="12" /> {}
        </Field.Root>

        <Field.Root mt={2}>
          <Field.Label fontSize="lg">{descLabel}</Field.Label>
          <Textarea name={descName} fontSize="lg" h="32" /> {}
        </Field.Root>

      </Fieldset.Root>
    </Box>
  )
}
return (
  <Container maxW="full" pl="40px">
    <Box maxW="1200px">

      <Box pt={12}>
        <Flex gap={8} direction={{ base: "column", md: "row" }}>
          <Box flex={1}>
            <AudienceBlock
              legend="Кто будет вашей аудиторией?"
              titleLabel="Название аудитории"
              titleName="audience_name"
              descLabel="Описание аудитории"
              descName="audience_description"
            />
          </Box>
          <Box flex={1}>
            <AudienceBlock
              legend="Какая ваша гипотеза?"
              titleLabel="Название гипотезы"
              titleName="hypothesis_name"
              descLabel="Описание гипотезы"
              descName="hypothesis_description"
            />
          </Box>
        </Flex>

        <Box mt={8}>
          <Select.Root
            collection={platformCollection}
            multiple
            size="lg"
            width="300px"
            mb={4}
          >
            <Select.HiddenSelect />
            <Select.Label fontSize="lg" fontWeight="bold">
              Каналы привлечения
            </Select.Label>
            <Select.Control>
              <Select.Trigger>
                <Select.ValueText placeholder="Выберите каналы" />
              </Select.Trigger>
              <Select.IndicatorGroup>
                <Select.Indicator />
              </Select.IndicatorGroup>
            </Select.Control>
            <Portal>
              <Select.Positioner>
                <Select.Content
                  style={{ minWidth: "var(--popper-anchor-width)" }}
                >
                  {platformCategories.map(([category, items]) => (
                    <Select.ItemGroup key={category}>
                      <Select.ItemGroupLabel>{category}</Select.ItemGroupLabel>
                      {items.map((item) => (
                        <Select.Item key={item.value} item={item}>
                          <Select.ItemIndicator />
                          {item.label}
                        </Select.Item>
                      ))}
                    </Select.ItemGroup>
                  ))}
                </Select.Content>
              </Select.Positioner>
            </Portal>
          </Select.Root>

          <Text fontSize="xs" color="gray.500" mb={2}>
            мама, я не могу остановиться
          </Text>

          <Button mt={2} colorScheme="blue" size="lg">
            ВПЕРЕД ВПЕРЕД ВПЕРЕД
          </Button>
        </Box>
      </Box>
    </Box>
  </Container>
)
}
